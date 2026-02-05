"""OpenTelemetry tracing and metrics (optional). No-op when disabled or not installed."""

import functools
import time
from typing import Any, Callable

from mcp_server.config import settings

# Optional OTel; no-op when not installed or disabled
_tracer = None
_meter = None
_tool_calls_counter = None
_tool_duration_histogram = None


def _init_otel() -> None:
    """Initialize tracer and meter when enabled and endpoint is set."""
    global _tracer, _meter, _tool_calls_counter, _tool_duration_histogram
    if not settings.otel_enabled or not settings.otel_exporter_otlp_endpoint:
        return
    try:
        from opentelemetry import metrics, trace
        from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        from opentelemetry.sdk.metrics import MeterProvider
        from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
    except ImportError:
        return

    resource = Resource.create(
        {"service.name": settings.otel_service_name or "kanoparty-mcp-server"}
    )
    endpoint = settings.otel_exporter_otlp_endpoint.rstrip("/")
    service_name = settings.otel_service_name or "kanoparty-mcp-server"
    version = settings.server_version or "0.1.0"

    # Tracer
    tracer_provider = TracerProvider(resource=resource)
    tracer_provider.add_span_processor(
        BatchSpanProcessor(OTLPSpanExporter(endpoint=f"{endpoint}/v1/traces"))
    )
    trace.set_tracer_provider(tracer_provider)
    _tracer = trace.get_tracer(service_name, version)

    # Meter
    metric_exporter = OTLPMetricExporter(endpoint=f"{endpoint}/v1/metrics")
    reader = PeriodicExportingMetricReader(metric_exporter, export_interval_millis=10000)
    meter_provider = MeterProvider(resource=resource, metric_readers=[reader])
    metrics.set_meter_provider(meter_provider)
    _meter = meter_provider.get_meter(service_name, version)
    _tool_calls_counter = _meter.create_counter(
        "mcp.tool.calls",
        description="Number of MCP tool invocations",
        unit="1",
    )
    _tool_duration_histogram = _meter.create_histogram(
        "mcp.tool.duration",
        description="Duration of MCP tool execution in seconds",
        unit="s",
    )

    # Instrument httpx so outbound API calls get spans (optional; skip if not installed)
    try:
        from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

        HTTPXClientInstrumentor().instrument()
    except Exception:  # noqa: S110 - optional dep or version mismatch; tracing works without it
        pass


def trace_tool(tool_name: str) -> Callable[[Callable], Callable]:
    """
    Decorator to trace a tool call (span + duration metric). No-op when OTel disabled.
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            if _tracer is None:
                return await func(*args, **kwargs)
            from opentelemetry.trace import Status, StatusCode

            with _tracer.start_as_current_span(
                f"mcp.tool.{tool_name}", attributes={"mcp.tool": tool_name}
            ) as span:
                start = time.perf_counter()
                try:
                    result = await func(*args, **kwargs)
                    span.set_status(Status(StatusCode.OK))
                    return result
                except Exception as e:
                    span.record_exception(e)
                    span.set_status(Status(StatusCode.ERROR, str(e)[:200]))
                    raise
                finally:
                    duration = time.perf_counter() - start
                    span.set_attribute("mcp.tool.duration_seconds", duration)
                    if _tool_calls_counter is not None:
                        _tool_calls_counter.add(1, {"tool": tool_name})
                    if _tool_duration_histogram is not None:
                        _tool_duration_histogram.record(duration, {"tool": tool_name})

        return wrapper

    return decorator


def init_observability() -> None:
    """Call once at startup to initialize OpenTelemetry (if enabled)."""
    _init_otel()

"""Tests for OpenTelemetry observability (trace_tool decorator and init)."""

from unittest.mock import MagicMock, patch

import pytest

from mcp_server.observability import init_observability, trace_tool


class TestTraceToolNoOp:
    """When OTel is disabled (_tracer is None), trace_tool is a no-op."""

    @pytest.mark.asyncio
    async def test_trace_tool_returns_result_when_tracer_none(self):
        """Wrapped function result is returned unchanged when tracer is None."""

        @trace_tool("test_tool")
        async def my_tool() -> str:
            return "ok"

        result = await my_tool()
        assert result == "ok"

    @pytest.mark.asyncio
    async def test_trace_tool_propagates_exception_when_tracer_none(self):
        """Exceptions propagate when tracer is None."""

        @trace_tool("test_tool")
        async def failing_tool() -> None:
            raise ValueError("expected")

        with pytest.raises(ValueError, match="expected"):
            await failing_tool()

    @pytest.mark.asyncio
    async def test_trace_tool_passes_args_kwargs_when_tracer_none(self):
        """Args and kwargs are passed through when tracer is None."""

        @trace_tool("test_tool")
        async def add(a: int, b: int, *, scale: int = 1) -> int:
            return (a + b) * scale

        assert await add(2, 3) == 5
        assert await add(2, 3, scale=10) == 50


class TestTraceToolWithTracer:
    """When _tracer is set, trace_tool uses start_as_current_span for context propagation."""

    @pytest.mark.asyncio
    async def test_uses_start_as_current_span(self):
        """Decorator uses start_as_current_span (context manager) when tracer is set."""
        mock_span = MagicMock()
        mock_tracer = MagicMock()
        mock_tracer.start_as_current_span.return_value.__enter__ = MagicMock(return_value=mock_span)
        mock_tracer.start_as_current_span.return_value.__exit__ = MagicMock(return_value=None)

        with (
            patch("mcp_server.observability._tracer", mock_tracer),
            patch("mcp_server.observability._tool_calls_counter", None),
            patch("mcp_server.observability._tool_duration_histogram", None),
        ):

            @trace_tool("my_tool")
            async def my_tool() -> str:
                return "done"

            result = await my_tool()
            assert result == "done"
            mock_tracer.start_as_current_span.assert_called_once()
            assert mock_tracer.start_as_current_span.call_args[0][0] == "mcp.tool.my_tool"
            call_kw = mock_tracer.start_as_current_span.call_args[1]
            assert call_kw.get("attributes") == {"mcp.tool": "my_tool"}
            mock_span.set_attribute.assert_called()
            mock_span.set_status.assert_called()

    @pytest.mark.asyncio
    async def test_records_exception_on_span_on_failure(self):
        """On exception, span.record_exception and set_status(ERROR) are called."""
        mock_span = MagicMock()
        mock_tracer = MagicMock()
        mock_tracer.start_as_current_span.return_value.__enter__ = MagicMock(return_value=mock_span)
        mock_tracer.start_as_current_span.return_value.__exit__ = MagicMock(return_value=None)

        with (
            patch("mcp_server.observability._tracer", mock_tracer),
            patch("mcp_server.observability._tool_calls_counter", None),
            patch("mcp_server.observability._tool_duration_histogram", None),
        ):

            @trace_tool("failing_tool")
            async def failing_tool() -> None:
                raise RuntimeError("boom")

            with pytest.raises(RuntimeError, match="boom"):
                await failing_tool()
            mock_span.record_exception.assert_called_once()
            mock_span.set_status.assert_called()


class TestInitObservability:
    """Tests for init_observability."""

    def test_init_observability_does_not_raise(self):
        """init_observability can be called without error (no-op when disabled)."""
        init_observability()

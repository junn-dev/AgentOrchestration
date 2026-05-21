import subprocess

from src.agent.runtime import AgentRuntime, RuntimeState


class CompletedProcess:
    returncode = 7

    def poll(self):
        return self.returncode


class HangingProcess:
    def __init__(self):
        self.returncode = None
        self.killed = False

    def poll(self):
        return self.returncode

    def send_signal(self, _signal):
        return None

    def wait(self, timeout=None):
        if timeout is not None and not self.killed:
            raise subprocess.TimeoutExpired(cmd="agent", timeout=timeout)
        self.returncode = -9
        return self.returncode

    def kill(self):
        self.killed = True


def test_crashed_runtime_records_exit_code_before_shutdown_cleanup():
    runtime = AgentRuntime()
    runtime._processes["agent-1"] = CompletedProcess()
    runtime._states["agent-1"] = RuntimeState.RUNNING

    assert runtime.get_state("agent-1") == RuntimeState.CRASHED
    assert runtime.get_failure_reason("agent-1") == "process exited with code 7"


def test_stop_records_forced_shutdown_reason_before_marking_stopped():
    runtime = AgentRuntime()
    runtime._processes["agent-1"] = HangingProcess()
    runtime._states["agent-1"] = RuntimeState.RUNNING

    assert runtime.stop("agent-1", timeout=1)
    assert runtime.get_state("agent-1") == RuntimeState.STOPPED
    assert runtime.get_failure_reason("agent-1") == (
        "shutdown timed out after 1s; process killed"
    )

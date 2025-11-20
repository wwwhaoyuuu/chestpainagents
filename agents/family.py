from state import WorkflowState
from tools.family_tools import make_120_call

def family_agent(state: WorkflowState):
    tool_result = make_120_call(state)
    return tool_result

from state import WorkflowState
from tools.patient_tools import generate_symptoms

def patient_agent(state: WorkflowState):
    tool_result = generate_symptoms(state)
    return tool_result

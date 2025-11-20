from state import WorkflowState
from config_local import llm
from tools.cardiologist_tools import activate_cath_lab
from langchain_core.messages import HumanMessage

def cardiologist_activate_agent(state: WorkflowState):
    """
    心内科医生：收到"同意介入"后启动导管室
    """
    current_time = state['simulation_time']
    log = []
    
    log.append(f"[T+{current_time}min] 心内科医生: 收到救护车的 '{state.get('family_consent')}' 通知。")
    tool_result = activate_cath_lab(state)
    
    return tool_result
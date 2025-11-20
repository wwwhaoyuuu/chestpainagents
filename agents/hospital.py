# /agents/hospital.py
from state import WorkflowState
from tools.hospital_tools import prepare_surgery_room, perform_pci

def cath_lab_agent(state: WorkflowState):
    """
    (V5.7) 智能体 7: 导管室团队 (阶段 3)
    - 步骤 7: 1. (并行) 准备手术 2. (串行) 等待患者 3. (执行) D2W
    """
    current_time = state['simulation_time'] # (这是 "激活" 的时间, T+30)
    log = []
    
    log.append(f"[T+{current_time}min] 导管室团队: 收到激活信号，开始准备手术...")
    prep_result = prepare_surgery_room(state)
    state.update(prep_result)
    arrival_time = state['simulation_time'] # (V5.7 简化)
    log.append(f"[T+{arrival_time}min] 导管室团队: 患者已到达导管室！")
    
    # --- 3. (执行) D2W (导丝通过) ---fa
    pci_result = perform_pci(state)
    state.update(pci_result)
    
    return state
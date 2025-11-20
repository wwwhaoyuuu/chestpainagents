# /tools/cardiologist_tools.py
from state import WorkflowState
import random

def activate_cath_lab(state: WorkflowState):
    """
    启动导管室
    """
    time_elapsed = 1
    new_time = state['simulation_time'] + time_elapsed
    
    log = state['log']
    log.append(f"[T+{new_time}min] 心内科医生: 启动导管室，导管室团队已激活！D2B计时开始。")
    metrics = state.get('metrics', {})
    metrics['d2b_timer_activated_time'] = new_time
    
    return {
        "simulation_time": new_time,
        "log": log,
        "metrics": metrics
    }
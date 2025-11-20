from langgraph.graph import StateGraph, END, START
from typing import Literal

from state import WorkflowState
from agents.patient import patient_agent
from agents.family import family_agent
from agents.dispatcher import dispatcher_agent
from agents.village_doctor import village_doctor_agent
from agents.cardiologist import cardiologist_activate_agent
from agents.hospital import cath_lab_agent
from tools.ambulance_tools import drive_to_hospital
from tools.hospital_tools import prepare_surgery_room, perform_pci

from agents.ambulance import (
    ambulance_drive_agent,
    ambulance_on_site_agent,  # <--- 新
    ambulance_en_route_agent  # <--- 新
)
# --- (已修正) 导入 Tools 作为节点 ---
from tools.ambulance_tools import (
    load_patient_to_ambulance, # <--- 新
    drive_to_hospital,
    drive_to_patient_ambulance,
)


def create_workflow():
    workflow = StateGraph(WorkflowState)
    
    # --- 1. 定义所有节点 ---
    workflow.add_node("patient", patient_agent)
    workflow.add_node("family", family_agent)
    workflow.add_node("dispatcher", dispatcher_agent)
    
    # 院前并行
    workflow.add_node("village_doctor", village_doctor_agent)
    # workflow.add_node("ambulance_drive", ambulance_drive_agent)
    workflow.add_node("ambulance_drive", drive_to_patient_ambulance)
    
    # 院前汇合 (粉色区域 @ AT_HOME)
    workflow.add_node("ambulance_on_site", ambulance_on_site_agent)
    
    # 状态转换 (粉 -> 黄 @ IN_AMBULANCE)
    workflow.add_node("load_patient", load_patient_to_ambulance) 
    
    # 救护车途中 (黄色区域 @ IN_AMBULANCE)
    workflow.add_node("ambulance_en_route", ambulance_en_route_agent)
    
    # 激活
    workflow.add_node("cardiologist_activate", cardiologist_activate_agent)
    
    # 院内并行
    workflow.add_node("ambulance_drive_to_hospital", drive_to_hospital) 
    workflow.add_node("cath_lab_prepare", prepare_surgery_room) 
    
    # 院内汇合 (绿色区域 @ IN_HOSPITAL)
    workflow.add_node("cath_lab_treat", perform_pci) 

    # --- 2. 定义边 ---
    workflow.set_entry_point("patient")
    workflow.add_edge("patient", "family")
    workflow.add_edge("family", "dispatcher")

    # 院前并行
    workflow.add_edge("dispatcher", "village_doctor")
    workflow.add_edge("dispatcher", "ambulance_drive")
    
    # 院前汇合 (栅栏)
    workflow.add_edge("village_doctor", "ambulance_on_site")
    workflow.add_edge("ambulance_drive", "ambulance_on_site")
    
    # (新) 流程: 现场治疗 -> 上车 -> 车上治疗
    workflow.add_edge("ambulance_on_site", "load_patient")
    workflow.add_edge("load_patient", "ambulance_en_route")
    
    # 车上治疗完成 -> 激活导管室
    workflow.add_edge("ambulance_en_route", "cardiologist_activate")
    
    # 院内并行 (栅栏)
    workflow.add_edge("cardiologist_activate", "ambulance_drive_to_hospital")
    workflow.add_edge("cardiologist_activate", "cath_lab_prepare")

    # 院内汇合 (栅栏)
    workflow.add_edge("ambulance_drive_to_hospital", "cath_lab_treat")
    workflow.add_edge("cath_lab_prepare", "cath_lab_treat")
    
    workflow.add_edge("cath_lab_treat", END) 

    app = workflow.compile()
    return app

#!/usr/bin/env python3
"""
简历管理相关的数据模型
"""

from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel

class ResumeUploadResponse(BaseModel):
    """简历上传响应模型"""
    id: str
    filename: str
    message: str

class ResumeInfo(BaseModel):
    """简历信息模型"""
    id: str
    filename: str
    status: str  # pending, analyzing, completed, error
    uploadTime: datetime
    fileSize: Optional[int] = None  # 文件大小（字节）
    analysis: Optional[Dict[str, Any]] = None
    tags: Optional[List[Dict[str, Any]]] = None
    analyzing: bool = False
    errorMessage: Optional[str] = None  # 错误信息

class ResumeListResponse(BaseModel):
    """简历列表响应模型"""
    resumes: List[ResumeInfo]
    total: int

class ResumeAnalysisResponse(BaseModel):
    """简历分析结果响应模型"""
    analysis: Dict[str, Any]
    tags: List[Dict[str, Any]]

class LanguageInfo(BaseModel):
    """语言能力信息"""
    Language: str
    Level: str

class EducationInfo(BaseModel):
    """教育经历信息"""
    UniversityName: str
    EducationBeginTime: str
    EducationEndTime: str
    Major: str
    Degree: str

class WorkInfo(BaseModel):
    """工作经历信息"""
    CompanyName: str
    PostName: str
    WorkBeginTime: str
    WorkEndTime: str
    WorkContent: str

class JobIntentionInfo(BaseModel):
    """求职意向信息"""
    ExpectedWorkType: str
    ExpectedWorkProvince: str
    ExpectedWorkCity: str
    ExpectedSalary: str
    ExpectedPost: str
    ExpectedTrade: str
    CurrSalary: str

class ProjectInfo(BaseModel):
    """项目经历信息"""
    ProjectName: str
    ProjectBeginTime: str
    ProjectEndTime: str
    ProjectContent: str
    ProjectResponsibilities: str
    ProjectUsageTechnology: str

class TrainingInfo(BaseModel):
    """培训经历信息"""
    TrainingAgency: str
    TrainingBeginTime: str
    TrainingEndTime: str
    TrainingContent: str

class ResumeAnalysis(BaseModel):
    """简历分析结果模型"""
    UserName: str = ""
    UserMobile: str = ""
    EMail: str = ""
    Gender: str = ""
    BirthDate: str = ""
    IdentityCode: str = ""
    CurrJobStatus: str = ""
    ExpectedWorkProvince: str = ""
    ExpectedWorkCity: str = ""
    CurrAddressProvince: str = ""
    CurrAddressCity: str = ""
    CurrentPostName: str = ""
    PersonalWorks: str = ""
    SkillsCertificate: str = ""
    SelfEvaluation: str = ""
    LanguagesList: List[LanguageInfo] = []
    EducationList: List[EducationInfo] = []
    WorksList: List[WorkInfo] = []
    JobIntentionList: List[JobIntentionInfo] = []
    ProcjectsList: List[ProjectInfo] = []  # 注意：这里保持原始拼写以兼容hr-system-new
    TrainingList: List[TrainingInfo] = []
    
    # 额外字段
    FirstDegree: str = ""
    Degree: str = ""
    BeginWorkTime: str = ""
    Industrys: str = ""

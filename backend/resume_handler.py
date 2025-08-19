#!/usr/bin/env python3
"""
简历处理工具
"""

import os
import uuid
import json
import time
import asyncio
import base64
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple

import aiofiles
from openai import AsyncOpenAI

from .resume_models import ResumeAnalysis, ResumeInfo

# 导入配置
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.resume_config import QWEN_API_BASE, QWEN_API_KEY, QWEN_MODEL, RESUME_STORAGE_DIR as STORAGE_DIR

# 配置
RESUME_STORAGE_DIR = Path(STORAGE_DIR)
RESUME_DATA_FILE = RESUME_STORAGE_DIR / "resume_data.json"

# 确保目录存在
RESUME_STORAGE_DIR.mkdir(exist_ok=True)

class ResumeHandler:
    """简历处理器"""
    
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=QWEN_API_KEY,
            base_url=QWEN_API_BASE
        )
    
    async def save_resume_file(self, file_content: bytes, filename: str, file_size: int = None) -> str:
        """保存简历文件并返回文件ID"""
        file_id = str(uuid.uuid4())
        file_ext = Path(filename).suffix.lower()
        saved_filename = f"{file_id}{file_ext}"
        file_path = RESUME_STORAGE_DIR / saved_filename
        
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(file_content)
        
        # 如果没有传入文件大小，使用文件内容长度
        if file_size is None:
            file_size = len(file_content)
        
        # 保存简历信息到数据文件
        resume_info = ResumeInfo(
            id=file_id,
            filename=filename,
            status="pending",
            uploadTime=datetime.now(),
            fileSize=file_size
        )
        
        await self._save_resume_info(resume_info)
        return file_id
    
    async def get_resume_list(self) -> List[ResumeInfo]:
        """获取简历列表"""
        resume_data = await self._load_resume_data()
        return [ResumeInfo(**item) for item in resume_data.values()]
    
    async def get_resume_info(self, resume_id: str) -> Optional[ResumeInfo]:
        """获取单个简历信息"""
        resume_data = await self._load_resume_data()
        if resume_id in resume_data:
            return ResumeInfo(**resume_data[resume_id])
        return None
    
    async def delete_resume(self, resume_id: str) -> bool:
        """删除简历"""
        resume_data = await self._load_resume_data()
        if resume_id not in resume_data:
            return False
        
        # 删除文件
        resume_info = resume_data[resume_id]
        filename = resume_info.get('filename', '')
        file_ext = Path(filename).suffix.lower()
        file_path = RESUME_STORAGE_DIR / f"{resume_id}{file_ext}"
        
        if file_path.exists():
            file_path.unlink()
        
        # 从数据中删除
        del resume_data[resume_id]
        await self._save_resume_data(resume_data)
        return True
    
    async def extract_text_from_file(self, resume_id: str) -> str:
        """从文件中提取文本内容"""
        resume_info = await self.get_resume_info(resume_id)
        if not resume_info:
            raise ValueError("简历不存在")
        
        filename = resume_info.filename
        file_ext = Path(filename).suffix.lower()
        file_path = RESUME_STORAGE_DIR / f"{resume_id}{file_ext}"
        
        if not file_path.exists():
            raise ValueError("简历文件不存在")
        
        try:
            if file_ext == '.pdf':
                return await self._extract_pdf_text(file_path)
            elif file_ext in ['.doc', '.docx']:
                return await self._extract_word_text(file_path)
            else:
                raise ValueError(f"不支持的文件格式: {file_ext}")
        except Exception as e:
            raise ValueError(f"文件内容提取失败: {str(e)}")
    
    async def analyze_resume(self, resume_id: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """分析简历，返回结构化信息和标签"""
        # 更新状态为分析中
        await self._update_resume_status(resume_id, "analyzing")
        
        try:
            # 提取文本内容
            text_content = await self.extract_text_from_file(resume_id)
            
            # 结构化分析
            structured_analysis = await self._structured_analysis(text_content, resume_id)
            
            # 标签提取
            tags = await self._extract_tags(text_content, resume_id)
            
            # 保存分析结果
            await self._save_analysis_result(resume_id, structured_analysis, tags)
            
            # 更新状态为完成
            await self._update_resume_status(resume_id, "completed")
            
            return structured_analysis, tags
            
        except Exception as e:
            # 更新状态为错误，并保存错误信息
            error_msg = str(e)
            await self._update_resume_status(resume_id, "error", error_msg)
            raise e
    
    async def get_analysis_result(self, resume_id: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """获取分析结果"""
        resume_info = await self.get_resume_info(resume_id)
        if not resume_info:
            raise ValueError("简历不存在")
        
        if resume_info.status != "completed":
            raise ValueError("简历尚未分析完成")
        
        return resume_info.analysis or {}, resume_info.tags or []
    
    async def _extract_pdf_text(self, file_path: Path) -> str:
        """提取PDF文本"""
        try:
            import PyPDF2
            
            text_content = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text_content += page.extract_text() + "\n"
            
            return text_content.strip()
        except ImportError:
            # 如果没有PyPDF2，尝试使用pdfplumber
            try:
                import pdfplumber
                
                text_content = ""
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        text = page.extract_text()
                        if text:
                            text_content += text + "\n"
                
                return text_content.strip()
            except ImportError:
                raise ValueError("请安装 PyPDF2 或 pdfplumber 库来处理PDF文件")
    
    async def _extract_word_text(self, file_path: Path) -> str:
        """提取Word文档文本"""
        try:
            import docx
            
            if file_path.suffix.lower() == '.docx':
                doc = docx.Document(file_path)
                text_content = ""
                for paragraph in doc.paragraphs:
                    text_content += paragraph.text + "\n"
                return text_content.strip()
            else:
                # 对于.doc文件，需要使用python-docx2txt或其他库
                try:
                    import docx2txt
                    return docx2txt.process(str(file_path))
                except ImportError:
                    raise ValueError("请安装 docx2txt 库来处理.doc文件")
                    
        except ImportError:
            raise ValueError("请安装 python-docx 库来处理Word文档")
    
    async def _structured_analysis(self, content: str, file_id: str) -> Dict[str, Any]:
        """结构化分析简历内容"""
        prompt = """# 任务
你是一位专业的简历结构化专家，专门负责从**简历内容**中提取关键信息，提取字段参考**字段说明**。

# 简历内容

###content###

# 字段说明

* UserName：姓名，直接提取，不做改动
* UserMobile：电话，直接提取，不做改动
* EMail：邮箱，直接提取，不做改动
* Gender：性别，如果写了性别，就输出"男"或"女"，如果没有，请输出"未知"
* IdentityCode：身份证号，直接提取，不做改动
* BirthDate：生日，请按照**日期格式**提取.没有则提取为空字符串，不得编造内容
* CurrJobStatus：目前工作状态。如果基本信息里面没有目前工作状态，提取为空字符串，如果是在职状态，提取为"在职"，如果是离职状态，提取为"离职"
* ExpectedWorkProvince：期望工作省份，去掉"省"，"自治区"，"市"，"特别行政区"这样的字眼，从北京,天津,河北,山西,内蒙古,辽宁,吉林,黑龙江,上海,江苏,浙江,安徽,福建,江西,山东,河南,湖北,湖南,广东,广西,海南,重庆,四川,贵州,云南,西藏,陕西,甘肃,青海,宁夏,新疆,台湾,香港,澳门中取值，如果没提供具体的省份，则提取为空字符串
* ExpectedWorkCity：期望工作城市，提取地级行政区，去掉"市"这样的字眼，没有则提取为空字符串
* CurrAddressProvince：现居住地省份，去掉"省"，"自治区"，"市"，"特别行政区"这样的字眼，从北京,天津,河北,山西,内蒙古,辽宁,吉林,黑龙江,上海,江苏,浙江,安徽,福建,江西,山东,河南,湖北,湖南,广东,广西,海南,重庆,四川,贵州,云南,西藏,陕西,甘肃,青海,宁夏,新疆,台湾,香港,澳门中取值，如果没提供具体的省份，则提取为空字符串
* CurrAddressCity：现居住地城市，提取地级行政区，去掉"市"这样的字眼，没有则提取为空字符串
* CurrentPostName：当前工作岗位名称。如果基本信息里面没有当前工作岗位名称，提取为空字符串
* PersonalWorks：个人作品，有则提取，无则为空，不要总结
* SkillsCertificate：技能证书，请从原文中提取，不得擅自增加内容，也不得编造内容，多个证书用逗号分隔
* SelfEvaluation：自我评价或者个人评价,简历中有则提取,无则为空,不要总结

* LanguagesList：语言能力列表，没有则列表为空
  * Language：语言名称（标准名称），比如中文，英文
  * Level：把原文中掌握该种语言的描述原原本本地提取出来，不要做加工。

* EducationList：教育经历列表，教育经历一定要按照从早到晚排序，没有则列表为空
  * UniversityName：院校全称，只提取，不改写
  * EducationBeginTime：入学时间，请按照**日期格式**提取.没有则提取为空字符串，不得编造内容
  * EducationEndTime：毕业时间，请按照**日期格式**提取.没有则提取为空字符串，不得编造内容
  * Major：专业名称，有则提取，无则为空，不要总结
  * Degree：学历，从后面的九个选项中取值输出：初中/高中/职高/博士/硕士/本科/大专/中专/专科；如果不在前面的九个选项中，则输出"未知"

* WorksList：工作经历列表，工作经历一定要按照从早到晚排序，没有则列表为空
  * CompanyName：公司名称
  * PostName：岗位名称
  * WorkBeginTime：工作开始时间，请按照**日期格式**提取.没有则提取为空字符串，不得编造内容
  * WorkEndTime：工作结束时间，请按照**日期格式**提取.没有则提取为空字符串，不得编造内容
  * WorkContent：工作内容，有则提取，无则设置为空，不要总结，不要把项目经历的内容提取到这个字段

* JobIntentionList：求职意向列表，没有则为空列表
  * ExpectedWorkType：期望工作类型，从原文中提取，如果期望工作类型是全职类型的，则输出"全职"，如果期望工作类型是兼职类型的，则输出"兼职"，其他情况，则输出"其他"
  * ExpectedWorkProvince：期望工作省份，去掉"省"，"自治区"，"市"，"特别行政区"这样的字眼，从北京,天津,河北,山西,内蒙古,辽宁,吉林,黑龙江,上海,江苏,浙江,安徽,福建,江西,山东,河南,湖北,湖南,广东,广西,海南,重庆,四川,贵州,云南,西藏,陕西,甘肃,青海,宁夏,新疆,台湾,香港,澳门中取值，如果没提供具体的省份，则提取为空字符串
  * ExpectedWorkCity：期望工作城市，提取地级行政区，去掉"市"这样的字眼，没有则提取为空字符串
  * ExpectedSalary：期望薪资，标准化到元，比如：1w标准化为10000，2k标准化为2000，11k-22k标准话为11000-22000，面议就提取为面议，没有就提取为空字符串
  * ExpectedPost：期望岗位，从原文中提取，不要改动，不要总结
  * ExpectedTrade：期望行业，从原文中提取，没有就提取为空字符串
  * CurrSalary：目前薪资，从原文中提取，没有就提取为空字符串

* ProcjectsList：项目经历列表，项目经历一定要按照从早到晚排序，没有则为空列表
  * ProjectName：项目名称
  * ProjectBeginTime：项目开始时间，请按照**日期格式**提取.没有则提取为空字符串，不得编造内容
  * ProjectEndTime：项目结束时间，请按照**日期格式**提取.没有则提取为空字符串，不得编造内容
  * ProjectContent：项目描述、背景、介绍、概述等，有则提取，无则为空。
  * ProjectResponsibilities：应聘者在该项目中负责的内容，有则提取，无则为空，不要和ProjectContent重复。
  * ProjectUsageTechnology：该项目使用的技术或架构，有则提取，无则为空，不要和ProjectContent重复。

* TrainingList：培训经历列表，培训经历一定要按照从早到晚排序，没有则列表为空
  * TrainingAgency：培训机构
  * TrainingBeginTime：培训开始时间，请按照**日期格式**提取.没有则提取为空字符串，不得编造内容
  * TrainingEndTime：培训结束时间，请按照**日期格式**提取.没有则提取为空字符串，不得编造内容
  * TrainingContent：培训内容，有则提取，无则设置为空，不要总结

# 输出模板

```json
{
    "UserName": "",
    "UserMobile": "",
    "EMail": "",
    "Gender": "",
    "BirthDate": "",
    "IdentityCode": "",
    "CurrJobStatus": "",
    "ExpectedWorkProvince": "",
    "ExpectedWorkCity": "",
    "CurrAddressProvince": "",
    "CurrAddressCity": "",
    "CurrentPostName": "",
    "PersonalWorks": "",
    "SkillsCertificate": "",
    "SelfEvaluation": "",
    "LanguagesList": [{
        "Language": "",
        "Level": ""
    }],
    "EducationList":[{
        "UniversityName": "",
        "EducationBeginTime": "",
        "EducationEndTime": "",
        "Major": "",
        "Degree": ""
    }],
    "WorksList": [{
        "CompanyName": "",
        "PostName": "",
        "WorkBeginTime": "",
        "WorkEndTime": "",
        "WorkContent": ""
    }],
    "JobIntentionList": [{
        "ExpectedWorkType": "",
        "ExpectedWorkProvince": "",
        "ExpectedWorkCity": "",
        "ExpectedSalary": "",
        "ExpectedPost": "",
        "ExpectedTrade": "",
        "CurrSalary": ""
    }],
    "ProcjectsList": [{
      "ProjectName": "",
      "ProjectBeginTime": "",
      "ProjectEndTime": "",
      "ProjectContent": "",
      "ProjectResponsibilities": "",
      "ProjectUsageTechnology": ""
    }],
    "TrainingList": [{
        "TrainingAgency": "",
        "TrainingBeginTime": "",
        "TrainingEndTime": "",
        "TrainingContent": ""
    }]
} 
```

# 输出要求：

1. 严格按照上述 **输出模板**输出，保证输出json格式正确，不允许额外的说明或解释。
2. 所有字段均严格根据**简历内容**提取，不得**擅自增加**内容，也不得**编造**内容，提取规则参考**字段说明**。
3. **简历内容**中无意义的编码内容不要提取出来
4. 如果**简历内容**中没提供具体的语言能力内容，则LanguagesList提取为空列表。
5. 如果**简历内容**中没提供具体的培训经历内容，则TrainingList提取为空列表。
6. 如果**简历内容**中没提供具体的教育经历内容，则EducationList提取为空列表。
7. 如果**简历内容**中没提供具体的项目经历内容，则ProcjectsList提取为空列表。
8. 如果**简历内容**中没提供具体的工作经历内容，则WorksList提取为空列表。
9. **日期格式**的字段：如果包含**年、月、日**请格式化成yyyy-mm-dd, 如果只包含**年、月**的请格式化成yyyy-mm， 如果只包含**年**的请格式化成yyyy，不要自己添加不存在的月或者日。
"""
        
        # 限制内容长度，避免超出模型限制
        max_content_length = 8000  # 限制简历内容长度
        if len(content) > max_content_length:
            content = content[:max_content_length] + "..."
            print(f"{file_id}---简历内容过长，已截断到{max_content_length}字符")
        
        prompt = prompt.replace("###content###", content)
        print(f"{file_id}---Prompt长度: {len(prompt)}")
        
        try:
            completion = await self.client.chat.completions.create(
                model=QWEN_MODEL,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=4000
            )
            
            result_text = completion.choices[0].message.content
            print(f"{file_id}---原始返回内容: {result_text[:500]}...")
            
            if not result_text or result_text.strip() == "":
                raise ValueError("API返回内容为空")
            
            # 清理返回的文本，提取JSON
            result_text = self._clean_json_response(result_text)
            print(f"{file_id}---清理后内容: {result_text[:500]}...")
            
            if not result_text or result_text.strip() == "":
                raise ValueError("清理后的JSON内容为空")
            
            result_json = json.loads(result_text)
            
            # 补充额外字段
            result_json = await self._enrich_analysis_data(result_json, file_id)
            
            return result_json
            
        except json.JSONDecodeError as e:
            print(f"JSON解析失败: {e}")
            print(f"尝试解析的内容: {result_text}")
            raise ValueError(f"API返回的内容不是有效的JSON格式: {str(e)}")
        except Exception as e:
            print(f"结构化分析失败: {e}")
            raise e
    
    async def _extract_tags(self, content: str, file_id: str) -> List[Dict[str, Any]]:
        """提取技能标签"""
        # 简化的标签提取，实际应用中可以使用更复杂的标签系统
        tags_prompt = """# 任务
请根据下面的简历内容，提取出该候选人的技能标签。

# 简历内容
###content###

# 要求
1. 从简历中识别技术技能、软技能、行业技能等
2. 每个标签应该是具体的技能名称
3. 按重要性排序，最多返回10个标签
4. 返回格式为JSON数组，每个元素包含技能名称和级别

# 输出格式
```json
[
    {"skill": "Python", "level": "熟练"},
    {"skill": "Java", "level": "精通"},
    {"skill": "项目管理", "level": "了解"}
]
```
"""
        
        tags_prompt = tags_prompt.replace("###content###", content)
        
        try:
            completion = await self.client.chat.completions.create(
                model=QWEN_MODEL,
                messages=[
                    {"role": "user", "content": tags_prompt}
                ],
                temperature=0.1,
                max_tokens=1000
            )
            
            result_text = completion.choices[0].message.content
            print(f"{file_id}---标签提取原始返回: {result_text[:200]}...")
            
            if not result_text or result_text.strip() == "":
                print(f"{file_id}---标签提取API返回为空")
                return []
            
            result_text = self._clean_json_response(result_text)
            print(f"{file_id}---标签提取清理后内容: {result_text[:200]}...")
            
            if not result_text or result_text.strip() == "":
                print(f"{file_id}---标签提取清理后内容为空")
                return []
            
            tags = json.loads(result_text)
            
            # 转换为标准格式
            formatted_tags = []
            for tag in tags:
                if isinstance(tag, dict) and 'skill' in tag:
                    formatted_tags.append({
                        'level1': tag.get('skill', ''),
                        'level2': tag.get('level', '了解')
                    })
            
            print(f"{file_id}---成功提取{len(formatted_tags)}个标签")
            return formatted_tags
            
        except json.JSONDecodeError as e:
            print(f"标签提取JSON解析失败: {e}")
            print(f"尝试解析的内容: {result_text}")
            return []
        except Exception as e:
            print(f"标签提取失败: {e}")
            return []

    async def infer_job_intentions(self, resume_id: str) -> List[str]:
        """通过AI推断简历的求职意向"""
        try:
            # 获取简历文本内容
            text_content = await self.extract_text_from_file(resume_id)
            
            inference_prompt = """# 任务
请根据下面的简历内容，推断该候选人最可能的求职意向。

# 简历内容
###content###

# 要求
1. 根据工作经历、项目经验、技能背景等推断最匹配的岗位
2. 返回1-2个最相关的岗位名称，优先返回最匹配的1个
3. 优先考虑技术栈匹配度和经验水平
4. 岗位名称要具体明确，如"Java后端开发工程师"而不是"开发"
5. 返回格式为JSON数组

# 输出格式
```json
[
    "Java后端开发工程师",
    "软件开发工程师"
]
```
"""
            
            inference_prompt = inference_prompt.replace("###content###", text_content)
            
            completion = await self.client.chat.completions.create(
                model=QWEN_MODEL,
                messages=[
                    {"role": "user", "content": inference_prompt}
                ],
                temperature=0.2,
                max_tokens=500
            )
            
            result_text = completion.choices[0].message.content
            print(f"{resume_id}---岗位推断原始返回: {result_text[:200]}...")
            
            if not result_text or result_text.strip() == "":
                print(f"{resume_id}---岗位推断API返回为空")
                return []
            
            result_text = self._clean_json_response(result_text)
            print(f"{resume_id}---岗位推断清理后内容: {result_text[:200]}...")
            
            if not result_text or result_text.strip() == "":
                print(f"{resume_id}---岗位推断清理后内容为空")
                return []
            
            job_intentions = json.loads(result_text)
            
            # 确保返回的是字符串列表
            if isinstance(job_intentions, list):
                filtered_intentions = [
                    intention for intention in job_intentions 
                    if isinstance(intention, str) and intention.strip()
                ]
                print(f"{resume_id}---成功推断{len(filtered_intentions)}个岗位意向")
                return filtered_intentions[:2]  # 最多返回2个
            else:
                print(f"{resume_id}---返回格式不正确，非数组格式")
                return []
                
        except json.JSONDecodeError as e:
            print(f"岗位推断JSON解析失败: {e}")
            print(f"尝试解析的内容: {result_text}")
            return []
        except Exception as e:
            print(f"岗位推断失败: {e}")
            return []
    
    async def _enrich_analysis_data(self, analysis: Dict[str, Any], file_id: str) -> Dict[str, Any]:
        """补充分析数据"""
        education_list = analysis.get("EducationList", [])
        works_list = analysis.get("WorksList", [])
        
        # 获取第一学历
        def get_first_degree(education_list: list):
            if len(education_list) == 0:
                return ""
            degree_list = [item.get("Degree") for item in education_list]
            if "本科" in degree_list:
                return "本科"
            elif "专科" in degree_list:
                return "专科"
            elif "大专" in degree_list:
                return "大专"
            elif "中专" in degree_list:
                return "中专"
            else:
                return degree_list[0] if degree_list else ""
        
        # 获取最高学历
        def get_last_degree(education_list: list):
            if len(education_list) == 0:
                return ""
            return education_list[-1].get("Degree", "")
        
        # 获取最早工作时间
        def get_begin_work_time(works_list: list):
            if len(works_list) == 0:
                return ""
            work_begin_times = [work.get("WorkBeginTime", "") for work in works_list if work.get("WorkBeginTime", "")]
            if not work_begin_times:
                return ""
            return min(work_begin_times)
        
        # 获取当前岗位名称
        def get_current_post_name(basic_info_dict: dict, work_experience_list: list) -> str:
            if basic_info_dict.get("CurrentPostName", "") == "":
                if len(work_experience_list) == 0:
                    return ""
                # 找到WorkBeginTime最大的工作经历
                max_work = max(work_experience_list, key=lambda x: x.get("WorkBeginTime", "") if x.get("WorkBeginTime", "") else "")
                return max_work.get("PostName", "")
            else:
                return basic_info_dict.get("CurrentPostName", "")
        
        # 获取所属行业（简化版）
        def get_industry(works_list: list) -> str:
            if len(works_list) == 0:
                return ""
            # 简化处理，返回最后一份工作的公司名称相关行业
            last_company = works_list[-1].get("CompanyName", "")
            # 这里可以根据公司名称推断行业，暂时返回空
            return "IT/互联网"  # 简化处理
        
        first_degree = get_first_degree(education_list)
        last_degree = get_last_degree(education_list)
        begin_work_time = get_begin_work_time(works_list)
        current_post_name = get_current_post_name(analysis, works_list)
        industry = get_industry(works_list)
        
        analysis["FirstDegree"] = first_degree
        analysis["Degree"] = last_degree
        analysis["BeginWorkTime"] = begin_work_time
        analysis["CurrentPostName"] = current_post_name
        analysis["Industrys"] = industry
        
        return analysis
    
    def _clean_json_response(self, text: str) -> str:
        """清理API响应，提取JSON内容"""
        import re
        
        if not text:
            return ""
        
        # 移除markdown代码块标记
        text = re.sub(r'^.*?```json\s*', '', text, flags=re.DOTALL | re.IGNORECASE).strip()
        text = re.sub(r'```.*?$', '', text, flags=re.DOTALL).strip()
        
        # 查找JSON对象或数组
        # 先尝试查找数组 [] (标签提取返回数组)
        array_start = text.find('[')
        array_end = text.rfind(']')
        
        # 再尝试查找对象 {} (结构化分析返回对象)
        obj_start = text.find('{')
        obj_end = text.rfind('}')
        
        # 选择最先出现的有效JSON结构
        if array_start != -1 and array_end != -1 and array_start < array_end:
            if obj_start == -1 or array_start < obj_start:
                text = text[array_start:array_end+1]
            elif obj_start != -1 and obj_end != -1 and obj_start < obj_end:
                text = text[obj_start:obj_end+1]
        elif obj_start != -1 and obj_end != -1 and obj_start < obj_end:
            text = text[obj_start:obj_end+1]
        else:
            # 如果都找不到，移除可能的前缀和后缀
            text = re.sub(r'^[^{[]*', '', text).strip()
            text = re.sub(r'[^}\]]*$', '', text[::-1])[::-1].strip()
        
        return text
    
    async def _load_resume_data(self) -> Dict[str, Any]:
        """加载简历数据"""
        if not RESUME_DATA_FILE.exists():
            return {}
        
        try:
            async with aiofiles.open(RESUME_DATA_FILE, 'r', encoding='utf-8') as f:
                content = await f.read()
                return json.loads(content) if content.strip() else {}
        except Exception:
            return {}
    
    async def _save_resume_data(self, data: Dict[str, Any]):
        """保存简历数据"""
        async with aiofiles.open(RESUME_DATA_FILE, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(data, ensure_ascii=False, indent=2, default=str))
    
    async def _save_resume_info(self, resume_info: ResumeInfo):
        """保存单个简历信息"""
        resume_data = await self._load_resume_data()
        resume_data[resume_info.id] = resume_info.dict()
        await self._save_resume_data(resume_data)
    
    async def _update_resume_status(self, resume_id: str, status: str, error_message: str = None):
        """更新简历状态"""
        resume_data = await self._load_resume_data()
        if resume_id in resume_data:
            resume_data[resume_id]['status'] = status
            if error_message:
                resume_data[resume_id]['errorMessage'] = error_message
            elif status != 'error':
                # 清除之前的错误信息（如果状态不是错误）
                resume_data[resume_id]['errorMessage'] = None
            await self._save_resume_data(resume_data)
    
    async def _save_analysis_result(self, resume_id: str, analysis: Dict[str, Any], tags: List[Dict[str, Any]]):
        """保存分析结果"""
        resume_data = await self._load_resume_data()
        if resume_id in resume_data:
            resume_data[resume_id]['analysis'] = analysis
            resume_data[resume_id]['tags'] = tags
            await self._save_resume_data(resume_data)

# 全局实例
resume_handler = ResumeHandler()

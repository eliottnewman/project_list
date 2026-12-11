from typing import Literal
from pydantic import BaseModel
from pydantic import ValidationError



class ServerDiagnosis(BaseModel):
        status: Literal["OK","WARNING","CRITICAL"]
        cpu: float
        memory: float
        disk: float
        reason: str


data = {
        "status": "CRITICAL",
        "cpu": 95,
        "memory": 70,
        "disk": 50,
        "reason": "CPU使用率过高"
}


try:
        result  = ServerDiagnosis(**data)

        print(result)
        print(result.status)
        print(result.cpu)
except ValidationError as e:
        print("数据格式不符合")
        print(e)





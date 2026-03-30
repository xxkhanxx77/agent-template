import sys
sys.path.insert(0,"")
from api.service.interview_service import InterviewService


service = InterviewService()
reply = service.chat(" what engine does d-max have ?")
print(f'\n AI : {reply}')

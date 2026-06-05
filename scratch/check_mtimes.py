import os
import time

files = [
    'static/index.html',
    'static/index.html.bak',
    'static/login.html',
    'static/login.html.bak',
    'C:/Users/abhij/.gemini/antigravity-ide/brain/39267ab8-edff-416c-8d17-58b8a395844c/task.md',
    'C:/Users/abhij/.gemini/antigravity-ide/brain/39267ab8-edff-416c-8d17-58b8a395844c/implementation_plan.md',
    'C:/Users/abhij/.gemini/antigravity-ide/brain/39267ab8-edff-416c-8d17-58b8a395844c/walkthrough.md'
]

for file in files:
    if os.path.exists(file):
        mtime = os.path.getmtime(file)
        print(f"{file}: {time.ctime(mtime)}")
    else:
        print(f"{file} does not exist")

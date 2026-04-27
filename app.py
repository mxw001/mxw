import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from openai import OpenAI

# 读取阿里云百炼 API Key
api_key = os.getenv("DASHSCOPE_API_KEY")
if not api_key:
    raise RuntimeError("请配置环境变量 DASHSCOPE_API_KEY")

# 初始化 OpenAI 客户端（兼容模式）
client = OpenAI(
    api_key=api_key,
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

app = FastAPI()

# 挂载静态文件（前端页面）
app.mount("/static", StaticFiles(directory="static"), name="static")

# 主页路由：返回聊天页面
@app.get("/", response_class=HTMLResponse)
async def get_index():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()

# 聊天接口：接收前端请求，调用大模型并返回回答
@app.post("/chat")
async def chat(request: Request):

    data = await request.json()
    user_message = data.get("message", "")

    if not user_message:
        return JSONResponse(content={"error": "消息不能为空"}, status_code=400)

    # 调用千问大模型
    completion = client.chat.completions.create(
        model="qwen-plus",
        messages=[
            {"role": "system", "content": "你是一个友好的客服助手，回答简洁明了。"},
            {"role": "user", "content": user_message}
        ]
    )

    reply = completion.choices[0].message.content
    return {"reply": reply}

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
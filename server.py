from fastapi import FastAPI, HTTPException
import uvicorn
import requests
from bs4 import BeautifulSoup 
from database import Database

app = FastAPI(title="ГОСТ API")
db = Database()

@app.get("/gosts")
def get_gosts():
    return db.get_all_gosts()

@app.post("/gosts/add")
def add_gost(gost: dict):  
    try:
        if "code" not in gost or "name" not in gost:
            raise HTTPException(status_code=400, detail="Отсутствуют обязательные данные")
        
        gost_id = db.add_gost(gost["code"], gost["name"], gost.get("url", ""))
        return {"id": gost_id, "message": "ГОСТ добавлен"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/gosts/{gost_id}")
def delete_gost(gost_id: int):
    if db.delete_gost(gost_id):
        return {"message": "ГОСТ удален"}
    raise HTTPException(status_code=404, detail="ГОСТ не найден")

@app.get("/search")
def search_gosts(query: str):
    try:
        url = f"https://docs.cntd.ru/search?q={query}"
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        respons = requests.get(url, headers=headers)
        respons.raise_for_status()      
        soup = BeautifulSoup(respons.text, 'html.parser')   
        gost = []       
        for link in soup.find_all('a'):  
            text = link.text.strip()
            href = link.get('href', '') 
        
            if 'гост' in text.lower():
                words = text.split()
                if words:
                    gost_code = words[0]
                else:
                    gost_code = "ГОСТ"

                if href.startswith('/'):
                    full_url = f"https://docs.cntd.ru{href}"
                else:
                    full_url = href

                gost_data = {
                    "code": gost_code,
                    "name": text,
                    "url": full_url
                    }
                gost.append(gost_data)
                
        return {
            "query": query,
            "gosts": gost[:15],
            "count": len(gost)
        }
        
    except Exception as e:
        return {"query": query, "gosts": [], "error": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
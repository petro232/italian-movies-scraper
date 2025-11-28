import requests
import json
from urllib.parse import  quote_plus
import aiohttp 
import asyncio
import os
import smtplib ,ssl
from email.mime.text import MIMEText


base_url=os.path.dirname(os.path.abspath(__file__))
try:
    with open(f"{base_url}/tmdb_api_key.txt","r",encoding="utf-8") as file:
        api_kei=file.read().strip()
except Exception as e:
    print("we could not read from api_kei file the error was :",e)



headers = {
    "accept": "application/json",
    "Authorization": f"Bearer  {api_kei}"}


def movie_name():
    names=[]
    with open(f"{base_url}/processing.json","r",encoding="utf-8") as json_file:
        all_data=json.load(json_file)
        # print(json.dumps(all_data,indent=4))
        for x in all_data:
            title=x["title"]
            clean_title=title.split(" (")[0]
            names.append(clean_title)
            print("we are checking :",clean_title)
    return names

async def get_movie_id(session,entering_url):
    async with session.get(entering_url,headers=headers) as req:
        x=await req.json()
        if x["results"]:

            return x["results"][0]["id"]
        else:
            return None
    return id


def checking_if(data):
    count=0
    origin_country=data.get("origin_country",[])
    if "IT" in origin_country:
        count+=1
    original_language=data.get("original_language","")
    if original_language == "it":
        count+=1
        # print(original_language)
    if count == 2:
        return "we are sure it's italian"
    elif count == 1 :
        return "we need to check more"
    else :
       return "not italian"


async def main():
    italian=[]
    not_sure=[]
    not_italian=[]
    names=movie_name()
    async with aiohttp.ClientSession() as session:
        for name in names:
            encoded_for_url=quote_plus(name)
            url = f"https://api.themoviedb.org/3/search/movie?query={encoded_for_url}"
            movie_id= await get_movie_id(session,url)
            if movie_id is None :
                print(f"could not find the movie : {name} ")

            url2=f"https://api.themoviedb.org/3/movie/{movie_id}"
            # req2=requests.get(url2,headers=headers)
            async with session.get(url2,headers=headers) as req2:
                data=await req2.json()
        

            result=checking_if(data)
            if result=="we are sure it's italian":
                italian.append(name)
            elif result=="we need to check more":
                not_sure.append(name)
            else :
                not_italian.append(name)
         
    return italian , not_sure , not_italian
    
if __name__=="__main__":

    italian,not_sure,not_italian=asyncio.run(main())

    print("italian movies are :",italian)

    print("the not sure are :",not_sure)

    print("the not italian are :",not_italian)
    
    file_name=f"{base_url}/cleaned_json_for_italian_movies.json"
    if os.path.exists(file_name):
        with open(file_name,"r",encoding="utf-8") as file:
            data=json.load(file)
    else:
        data={"italian":[],"not_sure":[]}
    # data["italian"].extend(italian)
    # data["not_sure"].extend(not_sure)

    for movie in italian:
        if movie  not in  data["italian"]:
            data["italian"].append(movie)
    for movie in not_sure:
        if movie not in data["not_sure"]:
            data["not_sure"].append(movie)


    with open(file_name,"w",encoding="utf-8") as file:
        json.dump(data,file,ensure_ascii=False,indent=4)


with open (f"{base_url}/email_pass_key.txt","r",encoding="utf-8") as f:
    password_key=f.read()
with open (f"{base_url}/email.conf.txt","r",encoding="utf-8") as file:
    reading_lines=file.readlines()
    sender_line=reading_lines[0].split("=")[1].strip()
    reciver_line=reading_lines[1].split("=")[1].strip()

email=sender_line
reciver=reciver_line
body=json.dumps(italian+not_sure,indent="4")
msg=MIMEText(body)
msg["Subject"]="ITALIAN MOVIES LIST"
msg["From"]=email
msg["To"]=reciver

smtp_server="smtp.gmail.com"
port = 587

context = ssl.create_default_context()
with smtplib.SMTP(smtp_server, port) as server:
    server.starttls(context=context)  # start TLS for security
    server.login(email, password_key)  # login using your email and key
    server.send_message(msg)  # send the email

print("email was just sent to you ")





 


    




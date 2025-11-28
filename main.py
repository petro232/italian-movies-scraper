from playwright.async_api import async_playwright
import asyncio
import random
import json
import os 



base_url=os.path.dirname(os.path.abspath(__file__))



def load_tracker():
    if not os.path.exists(f"{base_url}/tracking.json"):
        return 1
    with open (f"{base_url}/tracking.json","r") as f :
        data=json.load(f)
        return data["number"]
    
def save_tracker(page_number):
    with open(f"{base_url}/tracking.json","w") as f :
        json.dump({"number":page_number},f)



async def starting():
    pw = await async_playwright().start() 
    browser = await pw.chromium.launch(headless=True, slow_mo=100)
    context = await browser.new_context(
        viewport={'width': 1920, 'height': 1080},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    )
    page = await context.new_page()
    page.set_default_navigation_timeout(70000)
    return pw, browser, context, page

async def goingto(page):
    numberof_page = load_tracker()
    all_data=[]
    for x in range(2):
        url = f"https://letterboxd.com/films/popular/country/italy/page/{numberof_page}/"
        try:
            await page.goto(url, wait_until='commit')
            print(f"##################   scraping page {url} now ##########################")
            await page.wait_for_timeout(random.randint(5000, 12000))
            await page.mouse.wheel(0, 1000)
            await page.wait_for_selector("li.posteritem")
            movies = await page.query_selector_all("li.posteritem")
            for m in movies:
                title_tag = await m.query_selector("div.react-component")
                title = await title_tag.get_attribute("data-item-name") if title_tag else "NONE"
                movie_link_tag = await m.query_selector("a.frame")
                movie_link = await movie_link_tag.get_attribute("href") if movie_link_tag else "NONE"
                if movie_link != None:
                    all_data.append({"title":title,"movie_link":movie_link,"year":None,"director":None,"rating_avrage":None,"watched_by":None,"appears_in_lists":None,"liked_by":None})
        except Exception as e:
            print(f"error happened {e}")
        numberof_page += 1
        save_tracker(numberof_page)
    return page,all_data 

async def entering_indvdual_pages(page,all_data):
    url_base="https://letterboxd.com"
    await page.evaluate("window.scrollBy(0,800)")
    try :
        for x in all_data:
            url_to_go=url_base+x["movie_link"]
            await page.goto(url_to_go,wait_until='commit')
            await page.wait_for_timeout(random.randint(2000,4000))
            await page.evaluate("window.scrollBy(0,600)")
            await page.wait_for_timeout(1000)
            await page.evaluate("window.scrollBy(0,500)")
            year_tag=await page.query_selector("span.releasedate a")
            x["year"]=await year_tag.inner_text() if year_tag else "NONE"
            director_tag= await page.query_selector("a.contributor span.prettify")
            x["director"]=await director_tag.inner_text() if director_tag else "NONE"
            rating_avrage_tag=await page.query_selector("span.average-rating a")
            x["rating_avrage"]=await rating_avrage_tag.inner_text() if rating_avrage_tag else "NONE"
            watched_by_tag=await page.query_selector("div.production-statistic-list div.production-statistic.-watches")
            x["watched_by"]=await watched_by_tag.get_attribute("aria-label") if watched_by_tag else "NONE"
            appears_in_lists_tag=await page.query_selector("div.production-statistic.-lists a.tooltip")
            x["appears_in_lists"]=await appears_in_lists_tag.get_attribute("data-original-title") if appears_in_lists_tag else "NONE"
            liked_by_tag=await page.query_selector("div.production-statistic.-likes a.tooltip")
            x["liked_by"]=await liked_by_tag.get_attribute("data-original-title") if liked_by_tag else"NONE"
            print(f"director{x['director']}||||||||||| year{x['year']}||||||rating{x['rating_avrage']}|||||||")
    except Exception as e:
        print("on the function of entering indvdual page the error is",e)

async def run(): 
    pw, browser, context, page = await starting()
    page,all_data=await goingto(page)
    await entering_indvdual_pages(page,all_data)
    await browser.close()
    await pw.stop()
    try:
        with open(f"{base_url}/italian_movies.json","r",encoding="utf-8") as json_file:
            exsisting_data=json.load(json_file)
    except :
        exsisting_data=[]
    exsisting_data.extend(all_data)
    with open(f"{base_url}/italian_movies.json","w",encoding="utf-8") as json_file:
        json.dump(exsisting_data,json_file,indent=4)

    try:
        with open(f"{base_url}/processing.json","w",encoding="utf-8") as file:
            new_data=json.dump(all_data,file)
    except Exception as e :
        print("somthing wrong with dumbing new scraped data into json the error is :",e)

if __name__ == "__main__":
    asyncio.run(run())
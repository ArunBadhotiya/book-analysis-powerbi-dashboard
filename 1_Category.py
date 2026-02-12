import requests,json,os,codecs
import pandas as pd
from bs4 import BeautifulSoup
import mysql.connector



conn = mysql.connector.connect(
    username = "root",
    password = "",
    database = 'misc_bookstoscrape',
    host = 'localhost'
)

cursor = conn.cursor()


# filePath = os.getcwd()


HTMLFOLDER = "HTMLFOLDER"
HTMLFOLDER2 = "HTMLFOLDER\\Category"

if not os.path.exists(HTMLFOLDER): os.makedirs(HTMLFOLDER)
if not os.path.exists(HTMLFOLDER2): os.makedirs(HTMLFOLDER2)


filePath = os.path.dirname(os.path.abspath(__file__))   


def get_scraper(url,fullPath):
    
    print("scraper start...")
    
    header = {
        'DNT': '1',
        'Upgrade-Insecure-Requests': '1',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36',
        'sec-ch-ua': '"Not(A:Brand";v="8", "Chromium";v="144", "Google Chrome";v="144"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"'
  }
    
    respone = requests.get(url,headers=header)
    
    print(respone.status_code)
    
    if respone.status_code == 200:
        
        with open(fullPath,'w',encoding='utf-8') as f:
            f.write(respone.text)
        
        return respone.text    

    else:
        
        print(f"{respone.status_code} occur...")





def parser(data):
    
    
    soup = BeautifulSoup(data,'lxml')
    
    
    categoryListVal = soup.find('div',attrs={'class':'side_categories'})
    
    categoryList    = categoryListVal.find_all('a')
    
    # print(categoryList[0].text)
    # exit()
    
    for list in categoryList:
        
        
        
        categoryName = list.text.strip()
        
        CategoryUrl          = 'https://books.toscrape.com/catalogue/'+list.get('href','')
        
        if categoryName == 'Books':
            continue
        
        
        insert = "insert ignore into tbl_category(Category,CategoryUrl) values(%s,%s)"
        
        value  = (categoryName,CategoryUrl)
        
        cursor.execute(insert,value)
        conn.commit()


i  = 1
while i<2:

    url = f"https://books.toscrape.com/catalogue/page-{i}.html"
    
    # https://books.toscrape.com/catalogue/page-1.html
    
    fileName = f"data_{i}.html"
    
    fullPath = os.path.join(filePath,HTMLFOLDER2,fileName)
    
    # print(fullPath)
    # exit()
    
    if not os.path.exists(fullPath):
        data = get_scraper(url,fullPath)
        
    
    else:
        
        with open(fullPath,'r',encoding='utf-8') as f:
            
           data = f.read()           
            
    parser(data)
    i+=1
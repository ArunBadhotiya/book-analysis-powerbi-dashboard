import requests,json,os,codecs,re,math
import pandas as pd
from bs4 import BeautifulSoup
import mysql.connector



conn = mysql.connector.connect(
    username = "root",
    password = "",
    database = 'misc_bookstoscrape',
    host = 'localhost'
)

cursor = conn.cursor(dictionary=True)


# filePath = os.getcwd()


HTMLFOLDER = "HTMLFOLDER"
HTMLFOLDER2 = "HTMLFOLDER\\Listing"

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





def parser(data,category):
    
    
    soup = BeautifulSoup(data,'lxml')
    
    
    productList = soup.find_all('article',attrs={'class':'product_pod'})
    
    # categoryList    = categoryListVal.find_all('a')
    
    # print(categoryList[0].text)
    # exit()
    
    for list in productList:
        
        productName = list.find('h3').find('a').get('title')
        DetailUrlVal   = list.find('h3').find('a').get('href').replace('../../..', '')
        availability   = list.find('p',attrs={'class':'instock availability'}).text.strip()
        price          = list.find('p',attrs={'class':'price_color'}).text.strip()
        
        rating          = list.find('p',attrs={'class':'star-rating'}).get('class')[1]
                
        DetailUrl          = 'https://books.toscrape.com/catalogue'+DetailUrlVal
        
        insert = "insert ignore into tbl_listing(Category,productName,price,rating,avialability,URL) values(%s,%s,%s,%s,%s,%s)"
        
        value  = (category,productName,price,rating,availability,DetailUrl)
        
        cursor.execute(insert,value)
        conn.commit()



cursor.execute(f"select * from tbl_category where Extracted=0")

rows = cursor.fetchall()

# print(rows)
# exit()

for row in rows:
    
    

    category = row['Category'].strip()
    url      = row['CategoryUrl'].strip()
    
    # https://books.toscrape.com/catalogue/page-1.html
    
    fileName = f"{category}_1.html"
    
    print(fileName)
    
    fullPath = os.path.join(filePath,HTMLFOLDER2,fileName)
    
    if not os.path.exists(fullPath):
        data = get_scraper(url,fullPath)
        
    
    else:
        
        with open(fullPath,'r',encoding='utf-8') as f:
            
           data = f.read()           
    # exit()        
    parser(data,category)
    
    
    totalrecord = re.findall('<strong>(.*?)</strong> result',data)[0]
    
    totalrecord = int(totalrecord)
    
    
    if totalrecord>20:
        
        totalpage = math.ceil(totalrecord/20)
        print(totalrecord,totalpage)
        
        i=2
        
        while i<=totalpage:
            
            url_value = url.replace('index.html', '')
            
            fileName2 = f"{category}_{i}.html"
            
            print(fileName2)
            
            url2      = url_value+f'page-{i}.html'
            
            
            fullPath = os.path.join(filePath,HTMLFOLDER2,fileName2)
    
            if not os.path.exists(fullPath):
                data = get_scraper(url2,fullPath)
                
            
            else:
                
                with open(fullPath,'r',encoding='utf-8') as f:
                    
                    data = f.read() 
                    
            parser(data,category)        
            
            i+=1
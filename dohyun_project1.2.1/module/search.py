import pandas as pd

search_result = {
    "name" : [f"test{i}" for i in range(1,25)],
    "category" : [i for i in range(1,7)] * 4,
    "content" : [f"test{i}" for i in range(1, 25)]
}

data = pd.DataFrame(search_result)

category = list(set(data["category"].tolist()))


def simple_search(data:pd.DataFrame, keyword):
    results = []
    
    lower_keyword = keyword.lower()
    for i in data["name"].tolist():
        if lower_keyword in i.lower():
            results.append(data[data["name"] == i])
    
    return results

def category_search(data:pd.DataFrame, keyword, category):
    results = []
    
    lower_keyword = keyword.lower()
    
    for i in data["name"].tolist():
        if lower_keyword in i.lower():
            if str(data[data["name"] == i]["category"].tolist()[0]) == category: 
                results.append(data[data["name"] == i])
    
    return results
    

if __name__ == "__main__":
    print(data[data["name"] == "test1"]["category"].tolist()[0])
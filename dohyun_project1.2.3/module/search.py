import pandas as pd

search_result = {
    "name" : [f"test{i}" for i in range(1,25)],
    "category" : [f"{i}" for i in range(1,7)] * 4,
    "content" : [f"test{i}" for i in range(1, 25)]
}


data = pd.DataFrame(search_result)

category = list(dict.fromkeys(data["category"].tolist()))



def simple_search(data:pd.DataFrame, keyword):
    results = []
    
    lower_keyword = keyword.lower()
    for i in data["name"].tolist():
        if lower_keyword in i.lower():
            results.append(data[data["name"] == i])
    
    return results

def category_search(data:pd.DataFrame, keyword, category):
    dataset = []
    results = []
    
    lower_keyword = keyword.lower()
    
    for i in data["name"].tolist():
        if lower_keyword in i.lower():
            sim = jaccard_similiality(data[data["name"] == i]["category"].tolist(), category)
            if sim > 0:
                dataset.append([sim, i])
                
    dataset.sort(reverse=True, key=lambda x : x[0])
    for i in dataset:
        results.append(data[data["name"] == i[1]])
    
    return results

#자카드 유사도 계산
def jaccard_similiality(list1, list2):
    set1 = set(list1)
    set2 = set(list2)
    
    intersection = set1.intersection(set2)
    union = set1.union(set2)
    
    #0으로 나누기 방지
    if not union:
        return 1.0
    return len(intersection)/len(union)

def only_category_search(data:pd.DataFrame, category:list):
    dataset = []
    results = []
    
    for i in data["name"].tolist():
        sim = jaccard_similiality(data[data["name"] == i]["category"].tolist(), category)
        if sim > 0:
            dataset.append([sim, i])
            
    dataset.sort(reverse=True, key=lambda x : x[0])
    for i in dataset:
        results.append(data[data["name"] == i[1]])
    
    return results

    

if __name__ == "__main__":
    print(data[data["name"] == "test1"]["category"].tolist()[0])
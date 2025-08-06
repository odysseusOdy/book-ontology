
#### Schema 
[Link is here](https://migalkin.github.io/kgcourse2021/lectures/lecture3)

```
PREFIX ex: <URI> . # определения префиксов, используемых в запросе

# тип запроса		# искомые переменные 	# граф для поиска
SELECT 		      ?x ?y				FROM

WHERE {   # BGP
  }
# модификаторы результатов
ORDER BY <> LIMIT <> OFFSET <>
```



#### Usage python-script:
Install requiring libs
```bash
pip install rdflib
```

```bash
python book_loader.py
```

```bash
python sparql_requests_example.py 
```
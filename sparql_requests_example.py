from rdflib import Graph, Namespace
from rdflib.plugins.sparql import prepareQuery

g = Graph()
g.parse("book_ontology.ttl", format="turtle")
g.parse("book_data.ttl", format="turtle")

EX = Namespace("http://example.org/ontology/books#")
RDF = Namespace("http://www.w3.org/1999/02/22-rdf-syntax-ns#")
RDFS = Namespace("http://www.w3.org/2000/01/rdf-schema#")
XSD = Namespace("http://www.w3.org/2001/XMLSchema#")

def run_sparql_query(query_string, title="SPARQL Query Result"):
    print(f"\n--- {title} ---")
    q = prepareQuery(query_string, initNs={"ex": EX, "rdf": RDF, "rdfs": RDFS, "xsd": XSD})
    results = g.query(q)
    if not results:
        print("No results found.")
        return
    
    header = [str(var) for var in results.vars]
    print(" | ".join(header))
    print("-" * (sum(len(h) for h in header) + 3 * len(header)))

    for row in results:
        row_values = [str(row[var]) for var in results.vars]
        print(" | ".join(row_values))


# 1. Найти книги, изданные до 1950 года, и их авторов
query1 = """
SELECT ?bookTitle ?publicationYear ?authorName
WHERE {
    ?book rdf:type ex:Book ;
          ex:title ?bookTitle ;
          ex:publicationYear ?publicationYear ;
          ex:hasAuthor ?author .
    ?author ex:authorName ?authorName .
    FILTER (?publicationYear < "1950"^^xsd:gYear) .
}
ORDER BY ?publicationYear
"""
run_sparql_query(query1, "Books Published Before 1950 and Their Authors")

# 2. Посчитать количество книг в каждом жанре
query2 = """
SELECT ?genreName (COUNT(?book) AS ?bookCount)
WHERE {
    ?genre rdf:type ex:Genre ;
           ex:genreName ?genreName .
    OPTIONAL { ?book ex:hasGenre ?genre . } # Используем OPTIONAL, чтобы показать жанры без книг
}
GROUP BY ?genreName
ORDER BY ?genreName
"""
run_sparql_query(query2, "Book Count Per Genre")

# 3. Найти всех авторов, написавших более одной книги
query3 = """
SELECT ?authorName (COUNT(?book) AS ?booksWritten)
WHERE {
    ?author rdf:type ex:Author ;
            ex:authorName ?authorName .
    ?book ex:hasAuthor ?author .
}
GROUP BY ?authorName
HAVING (COUNT(?book) > 1)
"""
run_sparql_query(query3, "Authors Who Wrote More Than One Book")

# 4. Найти все сущности, связанные с "The Lord of the Rings" (прямые связи)
query4 = """
SELECT ?predicate ?object
WHERE {
    ex:lordOfTheRings ?predicate ?object .
}
"""
run_sparql_query(query4, "Direct Relations of 'The Lord of the Rings'")

# 5. Найти все названия книг и издательства, которые их выпустили (упорядочить по названию книги)
query5 = """
SELECT ?bookTitle ?publisherName
WHERE {
    ?book rdf:type ex:Book ;
          ex:title ?bookTitle ;
          ex:publishedBy ?publisher .
    ?publisher ex:publisherName ?publisherName .
}
ORDER BY ?bookTitle
"""
run_sparql_query(query5, "Books and Their Publishers")

# 6. Найти книги, которые НЕ являются фэнтези (NOT EXISTS)
query6 = """
SELECT ?bookTitle
WHERE {
    ?book rdf:type ex:Book ;
          ex:title ?bookTitle .
    FILTER NOT EXISTS {
        ?book ex:hasGenre ?genre .
        ?genre ex:genreName "Fantasy" .
    }
}
"""
run_sparql_query(query6, "Books That Are NOT Fantasy")

# 7. Найти URI всех книг и их метки (label)
query7 = """
SELECT ?bookURI ?label
WHERE {
    ?bookURI rdf:type ex:Book .
    OPTIONAL { ?bookURI rdfs:label ?label . } # Может быть, у экземпляров есть rdfs:label
}
"""
run_sparql_query(query7, "All Book URIs and Labels")

# 8. Найти авторов, чьи имена начинаются с "J."
query8 = """
SELECT ?authorName
WHERE {
    ?author rdf:type ex:Author ;
            ex:authorName ?authorName .
    FILTER STRSTARTS(?authorName, "J.") .
}
"""
run_sparql_query(query8, "Authors Whose Names Start With 'J.'")


# ----------------

# 1. Книги, написанные авторами, родившимися до определенной даты, и изданные конкретным издательством.
# (Комбинация нескольких условий и связей)
query_complex_1 = """
SELECT ?bookTitle ?authorName ?birthDate ?publisherName
WHERE {
    ?book rdf:type ex:Book ;
          ex:title ?bookTitle ;
          ex:hasAuthor ?author ;
          ex:publishedBy ?publisher .
    ?author ex:authorName ?authorName ;
            ex:birthDate ?birthDate .
    ?publisher ex:publisherName ?publisherName .
    FILTER (?birthDate < "1900-01-01"^^xsd:date && ?publisherName = "Allen & Unwin") .
}
ORDER BY ?bookTitle
"""
run_sparql_query(query_complex_1, "Books by Pre-1900 Authors Published by Allen & Unwin")

# 2. Найти все суперклассы для 'Novel' (транзитивно) - использование Property Paths с '*'
# rdfs:subClassOf* означает "ноль или более раз rdfs:subClassOf"
query_property_path_1 = """
SELECT ?subClass ?superClass
WHERE {
    ex:Novel rdfs:subClassOf* ?superClass .
    ?superClass rdfs:label ?superClassLabel . # Получаем читаемое имя
    ?subClass rdfs:subClassOf* ex:Novel .
    ?subClass rdfs:label ?subClassLabel .
}
"""
run_sparql_query(query_property_path_1, "All Superclasses of Novel (and subclasses of Novel)")

# Более сфокусированный запрос для Property Paths: получить только сам Novel и его суперклассы
query_property_path_1_focused = """
SELECT DISTINCT ?entity ?label
WHERE {
    {
        BIND(ex:Novel AS ?entity) # Включаем сам Novel
        ?entity rdfs:label ?label .
    }
    UNION
    {
        ex:Novel rdfs:subClassOf+ ?entity . # 'ex:Novel' является подклассом 'entity' (1 или более раз)
        ?entity rdfs:label ?label .
    }
}
"""
run_sparql_query(query_property_path_1_focused, "Novel and its direct/indirect superclasses")


# 3. Найти всех авторов и книги, которые они написали, а также (если есть) жанры этих книг.
# (Использование OPTIONAL для необязательных связей)
query_optional = """
SELECT ?authorName ?bookTitle ?genreName
WHERE {
    ?author rdf:type ex:Author ;
            ex:authorName ?authorName .
    OPTIONAL { # Книга может не существовать для автора, если у него нет книг в этой выборке
        ?book ex:hasAuthor ?author ;
              ex:title ?bookTitle .
        OPTIONAL { # Жанр может не существовать для книги
            ?book ex:hasGenre ?genre .
            ?genre ex:genreName ?genreName .
        }
    }
}
ORDER BY ?authorName ?bookTitle
"""
run_sparql_query(query_optional, "Authors, Books, and Optional Genres")


# 4. Найти все книги, которые являются либо Novel, либо были опубликованы "Allen & Unwin".
# (Использование UNION для объединения разных паттернов)
query_union = """
SELECT ?bookTitle
WHERE {
    { # Паттерн 1: Книги типа Novel
        ?book rdf:type ex:Novel ;
              ex:title ?bookTitle .
    }
    UNION
    { # Паттерн 2: Книги, опубликованные Allen & Unwin
        ?book ex:publishedBy ?publisher ;
              ex:title ?bookTitle .
        ?publisher ex:publisherName "Allen & Unwin" .
    }
}
ORDER BY ?bookTitle
"""
run_sparql_query(query_union, "Books that are Novels OR Published by Allen & Unwin")


# 5. Найти все объекты, до которых можно дойти из ex:theHobbit через ex:hasAuthor или ex:publishedBy (1 или более раз)
# (Property Paths с чередованием предикатов и квантификаторами)
query_path_alternation = """
SELECT DISTINCT ?reachableEntity
WHERE {
    ex:theHobbit (ex:hasAuthor|ex:publishedBy)+ ?reachableEntity .
}
"""
run_sparql_query(query_path_alternation, "Entities reachable from 'The Hobbit' via specific paths")

# 6. Найти всех авторов, связанных с книгами в жанре "Fantasy" (двухшаговый путь)
query_multi_hop = """
SELECT DISTINCT ?authorName
WHERE {
    ?author ex:hasAuthor ?book .
    ?book ex:hasGenre ?genre .
    ?genre ex:genreName "Fantasy" .
    ?author ex:authorName ?authorName .
}
ORDER BY ?authorName
"""
run_sparql_query(query_multi_hop, "Authors of Fantasy Books")
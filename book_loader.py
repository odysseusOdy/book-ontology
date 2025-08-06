from rdflib import Graph, Namespace
from rdflib.plugins.sparql import prepareQuery

g = Graph()
g.parse("book_ontology.ttl", format="turtle")
g.parse("book_data.ttl", format="turtle")

EX = Namespace("http://example.org/ontology/books#")

sparql_query = """
PREFIX ex: <http://example.org/ontology/books#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

SELECT ?bookTitle ?authorName
WHERE {
    ?book rdf:type ex:Book ;
          ex:title ?bookTitle ;
          ex:hasAuthor ?author .
    ?author ex:authorName ?authorName .
}
"""

results = g.query(sparql_query)

print("Books and Authors:")
for row in results:
    print(f"  Title: {row.bookTitle}, Author: {row.authorName}")

sparql_novel_query = """
PREFIX ex: <http://example.org/ontology/books#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

SELECT ?novelTitle
WHERE {
    ?novel rdf:type ex:Novel ;
           ex:title ?novelTitle .
}
"""
results_novel = g.query(sparql_novel_query)
print("\nNovels:")
for row in results_novel:
    print(f"  Title: {row.novelTitle}")
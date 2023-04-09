import requests
import urllib.parse


def sparql_to_url(endpoint, query):
    # Encode the query and endpoint as URL-safe strings
    encoded_query = urllib.parse.quote(query)
    # Build the full URL
    url = f"{endpoint}{encoded_query}"
    return url

API_KEY = "5f163e1d09ba6cd31c058f2cbc909519"
headers = {
    "Accept": "application/sparql-results+json",
    "x-api-key": API_KEY
}

endpoint="https://proxy.opendatagermany.io/api/ts/v1/kg/sparql?query="
query='''
PREFIX schema: <https://schema.org/>

SELECT ?lodgingBusiness ?name ?text ?latitude ?longitude ?city ?country ?postalCode ?starRatingValue  ?priceRange

WHERE {
  ?lodgingBusiness a schema:LodgingBusiness ;
                   schema:name ?name ;
                   schema:description [
                     schema:text ?text 
                   ];
                   schema:geo [
                     schema:latitude ?latitude ;
                     schema:longitude ?longitude
                   ] ;
                   schema:address [
                     schema:addressLocality ?city ;
                     schema:addressCountry ?country ;
                     schema:postalCode ?postalCode
                   ] ;
                   schema:starRating [
                     schema:ratingValue ?starRatingValue
                   ].
                   
    OPTIONAL {
        ?lodgingBusiness schema:priceRange ?priceRange .
      }
}
LIMIT 2
'''
response = requests.get(sparql_to_url(endpoint,query), headers=headers)
print(response.text)



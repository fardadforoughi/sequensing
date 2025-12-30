import requests
from xml.etree import ElementTree

def fetch_gene_info(gene_name, organism="Homo sapiens"):
    # جستجوی ژن در NCBI Entrez Gene
    search_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    search_params = {
        "db": "gene",
        "term": f"{gene_name}[gene] AND {organism}[orgn]",
        "retmode": "xml"
    }
    search_resp = requests.get(search_url, params=search_params)
    search_tree = ElementTree.fromstring(search_resp.content)
    id_list = search_tree.find(".//IdList")
    if id_list is None or len(id_list) == 0:
        print("ژن مورد نظر پیدا نشد.")
        return
    gene_id = id_list[0].text

    # دریافت اطلاعات ژن
    summary_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
    summary_params = {
        "db": "gene",
        "id": gene_id,
        "retmode": "xml"
    }
    summary_resp = requests.get(summary_url, params=summary_params)
    summary_tree = ElementTree.fromstring(summary_resp.content)
    docsum = summary_tree.find(".//DocumentSummary")
    if docsum is None:
        print("اطلاعات ژن یافت نشد.")
        return
    gene_symbol = docsum.findtext("Name")
    description = docsum.findtext("Description")
    chromosome = docsum.findtext("Chromosome")
    map_location = docsum.findtext("MapLocation")
    organism = docsum.find("Organism/ScientificName").text if docsum.find("Organism/ScientificName") is not None else "-"

    print(f"{'نام ژن':<10} | {'توضیحات':<30} | {'کروموزوم':<10} | {'موقعیت':<15} | {'گونه':<15}")
    print("-"*90)
    print(f"{gene_symbol:<10} | {description:<30} | {chromosome:<10} | {map_location:<15} | {organism:<15}")

if __name__ == "__main__":
    gene = input("نام ژن را وارد کنید (مثلاً BRCA1): ")
    fetch_gene_info(gene)

def translate_to_persian(text):
    if not text:
        return None
    try:
        url = "https://translate.googleapis.com/translate_a/single"
        params = {
            "client": "gtx",
            "sl": "en",
            "tl": "fa",
            "dt": "t",
            "q": text
        }
        resp = requests.get(url, params=params, verify=False)
        if resp.status_code == 200:
            result = resp.json()
            return result[0][0][0]
    except Exception:
        pass
    return text

def find_first_aug(sequence):
    if not sequence:
        return None, None
    seq = sequence.upper().replace("\n", "").replace(" ", "")
    idx = seq.find("AUG")
    if idx == -1:
        return None, None
    return idx+1, seq[idx:idx+3]
from flask import Flask, render_template_string, request
import requests
import json
from xml.etree import ElementTree

app = Flask(__name__)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="fa">
<head>
    <meta charset="UTF-8">
    <title>اطلاعات ژن از NCBI</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
      .codon-0 { color: #16a34a; font-weight: bold; }
      .codon-1 { color: #2563eb; font-weight: bold; }
      .codon-2 { color: #d97706; font-weight: bold; }
      .codon-aug { color: #be185d; background: #fce7f3; border-radius: 0.25rem; padding: 0 2px; font-weight: bold; }
    </style>
</head>
<body class="bg-gradient-to-br from-blue-50 to-purple-100 min-h-screen flex flex-col items-center justify-center">
    <div class="w-full max-w-2xl bg-white rounded-2xl shadow-2xl p-8 mt-10 border border-blue-100">
        <h2 class="text-3xl font-extrabold text-center text-blue-700 mb-8 tracking-tight">جستجوی اطلاعات ژن از NCBI</h2>
        <form method="get" class="flex flex-col sm:flex-row items-center justify-center gap-4 mb-10">
            <label class="flex items-center gap-2 text-gray-700 text-lg">
                <span>نام ژن:</span>
                <input type="text" name="gene" value="{{ gene|default('BRCA1') }}" class="border-2 border-blue-200 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-400 transition" />
            </label>
            <button type="submit" class="bg-gradient-to-r from-blue-500 to-purple-500 text-white px-8 py-2 rounded-lg shadow hover:from-blue-600 hover:to-purple-600 transition font-bold">جستجو</button>
        </form>
        {% if result %}
        <div class="overflow-x-auto">
            <table class="w-full border rounded-xl text-center mb-8 shadow-sm">
                <thead class="bg-blue-100">
                    <tr>
                        <th class="py-3 px-4">نام ژن</th>
                        <th class="py-3 px-4">توضیحات</th>
                        <th class="py-3 px-4">کروموزوم</th>
                        <th class="py-3 px-4">موقعیت</th>
                        <th class="py-3 px-4">گونه</th>
                    </tr>
                </thead>
                <tbody>
                    <tr class="border-t">
                        <td class="py-3 px-4 font-bold text-blue-700">{{ result['gene_symbol'] }}</td>
                        <td class="py-3 px-4">{{ result['description'] }}</td>
                        <td class="py-3 px-4">{{ result['chromosome'] }}</td>
                        <td class="py-3 px-4">{{ result['map_location'] }}</td>
                        <td class="py-3 px-4">{{ result['organism'] }}</td>
                    </tr>
                </tbody>
            </table>
        </div>
        {% if result['gene_summary_fa'] %}
        <div class="text-center text-base text-blue-800 font-semibold mb-8 bg-blue-50 rounded-xl py-4 px-6 border border-blue-200 shadow">کاربرد ژن: {{ result['gene_summary_fa'] }}</div>
        {% endif %}
        {% if result['sequence'] %}
        <div class="text-center font-bold text-blue-700 mb-2 text-lg">توالی نوکلئوتیدی:</div>
        <div class="text-center text-xs text-gray-400 mb-1">شروع توالی: <span class="font-mono text-green-700">1</span></div>
        <div class="bg-gray-900 rounded-xl p-4 font-mono text-xs text-left overflow-x-auto mb-6 border border-gray-300 text-green-200 shadow-inner" dir="ltr" style="line-height:2;">
            {% set seq = result['sequence'] %}
            {% set aug_found = false %}
            {% for i in range(0, seq|length, 60) %}
                {% set line = seq[i:i+60] %}
                {% for j in range(0, line|length, 3) %}
                    {% set codon = line[j:j+3] %}
                    {% if codon|length == 3 %}
                        {% if codon == 'AUG' and not aug_found %}
                            <span class="codon-aug">{{ codon }}</span>{% set aug_found = true %}
                        {% elif codon == 'AUG' %}
                            <span class="codon-1">{{ codon }}</span>
                        {% else %}
                            <span class="codon-{{ loop.index0 % 3 }}">{{ codon }}</span>
                        {% endif %}
                    {% else %}
                        <span>{{ codon }}</span>
                    {% endif %}
                {% endfor %}<br>
            {% endfor %}
        </div>
        <div class="text-center font-bold text-purple-700 mb-2 text-lg">رونوشت مکمل معکوس:</div>
        <div class="bg-gray-800 rounded-xl p-4 font-mono text-xs text-left overflow-x-auto mb-6 border border-gray-300 text-pink-200 shadow-inner" dir="ltr" style="line-height:2;">
            {% set comp = {'A':'U','U':'A','G':'C','C':'G','T':'A'} %}
            {% set revcomp = '' %}
            {% for n in seq[::-1] %}{% set _ = revcomp.__add__(comp.get(n, n)) %}{% endfor %}
            {% for i in range(0, seq|length, 60) %}
                {{ revcomp[i:i+60] }}<br>
            {% endfor %}
        </div>
        {% if result['aug_pos'] %}
        <div class="text-center text-green-700 font-bold mb-2">اولین AUG در موقعیت {{ result['aug_pos'] }} ({{ result['aug_triplet'] }})</div>
        {% endif %}
        {% endif %}
        {% elif error %}
        <div class="text-center text-red-600 font-bold mt-8 text-lg">{{ error }}</div>
        {% endif %}
    </div>
    <footer class="mt-10 text-gray-400 text-xs">ساخته شده با ❤️ توسط شما</footer>
</body>
</html>
'''

def fetch_gene_info(gene_name, organism="Homo sapiens"):
    search_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    search_params = {
        "db": "gene",
        "term": f"{gene_name}[gene] AND {organism}[orgn]",
        "retmode": "xml"
    }
    search_resp = requests.get(search_url, params=search_params, verify=False)
    search_tree = ElementTree.fromstring(search_resp.content)
    id_list = search_tree.find(".//IdList")
    if id_list is None or len(id_list) == 0:
        return None, "ژن مورد نظر پیدا نشد."
    gene_id = id_list[0].text
    summary_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
    summary_params = {
        "db": "gene",
        "id": gene_id,
        "retmode": "xml"
    }
    summary_resp = requests.get(summary_url, params=summary_params, verify=False)
    summary_tree = ElementTree.fromstring(summary_resp.content)
    docsum = summary_tree.find(".//DocumentSummary")
    if docsum is None:
        return None, "اطلاعات ژن یافت نشد."
    gene_symbol = docsum.findtext("Name")
    description = docsum.findtext("Description")
    chromosome = docsum.findtext("Chromosome")
    map_location = docsum.findtext("MapLocation")
    organism_name = docsum.find("Organism/ScientificName").text if docsum.find("Organism/ScientificName") is not None else "-"
    gene_summary = docsum.findtext("Summary")

    # گرفتن توالی نوکلئوتیدی ژن
    gene_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    elink_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi"
    elink_params = {
        "dbfrom": "gene",
        "db": "nucleotide",
        "id": gene_id,
        "linkname": "gene_nuccore_refseqrna",
        "retmode": "xml"
    }
    elink_resp = requests.get(elink_url, params=elink_params, verify=False)
    elink_tree = ElementTree.fromstring(elink_resp.content)
    nuc_id_elem = elink_tree.find(".//LinkSetDb/Link/Id")
    sequence = None
    if nuc_id_elem is not None:
        nuc_id = nuc_id_elem.text
        efetch_params = {
            "db": "nucleotide",
            "id": nuc_id,
            "rettype": "fasta",
            "retmode": "text"
        }
        efetch_resp = requests.get(gene_url, params=efetch_params, verify=False)
        fasta = efetch_resp.text
        lines = fasta.splitlines()
        if len(lines) > 1:
            sequence = ''.join(lines[1:])
    gene_summary_fa = translate_to_persian(gene_summary) if gene_summary else None
    aug_pos, aug_triplet = find_first_aug(sequence)
    return {
        "gene_symbol": gene_symbol,
        "description": description,
        "chromosome": chromosome,
        "map_location": map_location,
        "organism": organism_name,
        "sequence": sequence,
        "gene_summary": gene_summary,
        "gene_summary_fa": gene_summary_fa,
        "aug_pos": aug_pos,
        "aug_triplet": aug_triplet
    }, None

@app.route("/", methods=["GET"])
def index():
    gene = request.args.get("gene", "BRCA1")
    result, error = fetch_gene_info(gene)
    return render_template_string(HTML_TEMPLATE, gene=gene, result=result, error=error)

if __name__ == "__main__":
    app.run(debug=True, port=5004)

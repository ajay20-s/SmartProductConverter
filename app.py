from flask import Flask, render_template, request, jsonify
from lxml import etree
import json
from pathlib import Path
import xml.etree.ElementTree as ET

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "products.json"
XSD_FILE = BASE_DIR / "schemas" / "products.xsd"
XMI_SAMPLE = BASE_DIR / "samples" / "product_model.xmi"

def load_products():
    if not DATA_FILE.exists():
        return []
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))

def save_products(products):
    DATA_FILE.parent.mkdir(exist_ok=True)
    DATA_FILE.write_text(json.dumps(products, indent=2), encoding="utf-8")

def products_to_xml(products):
    root = ET.Element("products")
    for item in products:
        product = ET.SubElement(root, "product", id=str(item["id"]))
        ET.SubElement(product, "name").text = str(item["name"])
        ET.SubElement(product, "price").text = str(item["price"])
        ET.SubElement(product, "manufacturer").text = str(item["manufacturer"])
    return ET.tostring(root, encoding="unicode", xml_declaration=True)

def validate_xml(xml_text):
    schema_doc = etree.parse(str(XSD_FILE))
    schema = etree.XMLSchema(schema_doc)
    try:
        doc = etree.fromstring(xml_text.encode("utf-8"))
    except etree.XMLSyntaxError as exc:
        return False, f"XML syntax error: {exc}"
    if schema.validate(doc):
        return True, "XML is well-formed and valid against products.xsd."
    return False, "; ".join(str(err) for err in schema.error_log)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/products", methods=["GET"])
def get_products():
    return jsonify(load_products())

@app.route("/api/products", methods=["POST"])
def add_product():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name", "")).strip()
    manufacturer = str(payload.get("manufacturer", "")).strip()
    try:
        price = float(payload.get("price", 0))
    except (TypeError, ValueError):
        return jsonify(error="Price must be a number."), 400
    if len(name) < 3:
        return jsonify(error="Product name must contain at least 3 characters."), 400
    if price <= 0:
        return jsonify(error="Price must be greater than zero."), 400
    if not manufacturer:
        return jsonify(error="Manufacturer is required."), 400
    products = load_products()
    new_id = max([int(p["id"]) for p in products], default=100) + 1
    products.append({"id": new_id, "name": name, "price": price, "manufacturer": manufacturer})
    save_products(products)
    return jsonify(products[-1]), 201

@app.route("/api/products/<int:product_id>", methods=["DELETE"])
def remove_product(product_id):
    products = load_products()
    updated = [p for p in products if int(p["id"]) != product_id]
    if len(updated) == len(products):
        return jsonify(error="Product not found."), 404
    save_products(updated)
    return jsonify(message="Product deleted.")

@app.route("/api/xml", methods=["GET"])
def get_xml():
    return jsonify(xml=products_to_xml(load_products()))

@app.route("/api/validate", methods=["POST"])
def validate():
    payload = request.get_json(silent=True) or {}
    xml_text = payload.get("xml", "")
    if not xml_text.strip():
        return jsonify(valid=False, message="Paste XML to validate.")
    valid, message = validate_xml(xml_text)
    return jsonify(valid=valid, message=message)

@app.route("/api/convert/xml-to-json", methods=["POST"])
def xml_to_json():
    payload = request.get_json(silent=True) or {}
    xml_text = payload.get("xml", "")
    try:
        root = ET.fromstring(xml_text)
        result = {"products": []}
        for node in root.findall("product"):
            result["products"].append({
                "id": node.get("id", ""),
                "name": node.findtext("name", default=""),
                "price": node.findtext("price", default=""),
                "manufacturer": node.findtext("manufacturer", default="")
            })
        return jsonify(output=json.dumps(result, indent=2))
    except ET.ParseError as exc:
        return jsonify(error=f"Could not parse XML: {exc}"), 400

@app.route("/api/convert/json-to-xml", methods=["POST"])
def json_to_xml():
    payload = request.get_json(silent=True) or {}
    try:
        data = json.loads(payload.get("json", ""))
        items = data["products"]
        if not isinstance(items, list):
            raise ValueError("'products' must be an array.")
        return jsonify(output=products_to_xml(items))
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        return jsonify(error=f"Could not convert JSON: {exc}"), 400

@app.route("/api/xmi", methods=["GET"])
def inspect_xmi():
    try:
        tree = ET.parse(XMI_SAMPLE)
        root = tree.getroot()
        ns = {"uml": "http://www.eclipse.org/uml2/5.0.0/UML"}
        model = root.find(".//uml:Model", ns)
        model_name = model.attrib.get("name", "Unnamed model") if model is not None else "Unnamed model"
        classes = []
        for cls in root.findall(".//uml:packagedElement", ns):
            if cls.attrib.get("{http://www.omg.org/spec/XMI/20131001}type") == "uml:Class":
                attrs = [a.attrib.get("name", "") for a in cls.findall("uml:ownedAttribute", ns)]
                classes.append({"name": cls.attrib.get("name", "Unnamed class"), "attributes": attrs})
        return jsonify(model=model_name, classes=classes,
                       note="This sample illustrates UML model information serialized in XMI. XMI exports can vary by modelling tool and version.")
    except (ET.ParseError, OSError) as exc:
        return jsonify(error=str(exc)), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

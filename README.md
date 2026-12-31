# Smart Product Converter

A small interview-demo application showing practical XML, XSD, JSON and XMI operations.

## Features
- Add and delete sample product records (stored in `data/products.json`).
- Generate XML from the product records.
- Validate XML against `schemas/products.xsd` using `lxml`.
- Convert XML to JSON and JSON to XML.
- Inspect a small sample XMI file and list UML classes and their attributes.

## Run locally
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000.

## Deploy to Render
1. Push this folder to a GitHub repository.
2. In Render, choose **New + → Web Service** and connect the repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Choose a Python runtime and deploy.

The included `render.yaml` can also be used for a Render Blueprint.

## Important demo limitation
This is intentionally a lightweight interview demonstration. Product records are stored in a local JSON file. Render free web services may restart or redeploy with an ephemeral filesystem, so changes made through the app are not guaranteed to persist across restarts/redeploys. The included sample records are restored from the repository file on a fresh deployment. For production, use a managed database or persistent storage.

## Suggested interview walkthrough
1. Add a product and show the generated XML.
2. Validate the XML successfully.
3. Change `<price>55000</price>` to `<price>Expensive</price>` and validate again to show the XSD error.
4. Convert XML to JSON and JSON back to XML.
5. Open the XMI Explorer and explain that XMI is an XML-based interchange format for UML/model information. Actual XMI layouts vary by modelling tool and version.

## Core concepts
- XML element: `<name>Laptop</name>`
- XML attribute: `id="101"`
- XSD: schema rules for XML structure and values
- Parsing: reading structured data into program objects
- Serialization: converting program data into a text format such as JSON/XML
- XMI: XML Metadata Interchange, used to exchange model information between compatible tools

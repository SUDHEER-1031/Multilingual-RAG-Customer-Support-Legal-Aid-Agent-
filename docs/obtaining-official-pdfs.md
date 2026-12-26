# Obtaining Authentic Official Government & Legal Aid PDFs

NyayaMitra AI answers strictly from the PDFs uploaded by an administrator. For development and evaluation, `sample_docs/generate_sample_pdfs.py` generates three starter reference PDFs modeled on public scheme and statutory frameworks (`pm_kisan_farmer_welfare_reference.pdf`, `nalsa_free_legal_aid_handbook.pdf`, and `rti_and_consumer_rights_guide.pdf`).

For production or real-world demonstrations, download authentic official PDFs from verified government portals and upload them through the **Admin Dashboard (`/admin`)**:

## 1. Central Government Schemes & Guidelines
- **National Portal of India**: `https://www.india.gov.in`
- **myScheme Official Portal**: `https://www.myscheme.gov.in` (download scheme guidelines and official circulars)
- **PM-KISAN Portal**: `https://pmkisan.gov.in` (Operational Guidelines PDFs & FAQs)
- **Ministry of Rural Development / Agriculture / Social Justice**: Official Gazette PDFs (`egazette.gov.in`)

## 2. State Government Portals (Telugu & Hindi Regional Documents)
- **Telangana Official Portal / Meeseva / Rythu Bharosa**: `https://www.telangana.gov.in` (Official G.O.s and scheme circulars in Telugu and English)
- **Andhra Pradesh Official Portal**: `https://www.ap.gov.in` (Telugu & English government orders)
- **Uttar Pradesh / Bihar / MP / Rajasthan Portals**: Official Hindi scheme notifications (`up.gov.in`, `jansoochna.rajasthan.gov.in`)

## 3. Legal Aid & Statutory Rights Documents
- **National Legal Services Authority (NALSA)**: `https://nalsa.gov.in` (Legal Services Authorities Act 1987, NALSA Schemes, Legal Aid Handbooks)
- **India Code (Official Bare Acts)**: `https://www.indiacode.nic.in` (Constitution of India, RTI Act 2005, Consumer Protection Act 2019, Bharatiya Nyaya Sanhita)
- **Department of Consumer Affairs**: `https://consumeraffairs.nic.in` and `https://edaakhil.nic.in`

## Upload Best Practices
1. Prefer **text-searchable official PDFs** (not camera photos/scanned images without OCR).
2. Always populate **Jurisdiction** (`Central`, `Telangana`, `Andhra Pradesh`, etc.), **Publication Date**, and **Official Portal URL** during upload so staleness warnings and citations remain accurate.
3. When a scheme circular is updated, use **Reprocess** in the Admin Dashboard to increment the document version while automatically deactivating outdated chunk vectors.

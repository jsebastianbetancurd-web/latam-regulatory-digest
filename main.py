import os
import json
from dotenv import load_dotenv
from loguru import logger

from scrapers.banxico import scrape_recent_publications as scrape_banxico
from scrapers.sfc import scrape_recent_publications as scrape_sfc
from scrapers.banrep import scrape_recent_publications as scrape_banrep
from scrapers.cnbv import scrape_recent_publications as scrape_cnbv
from scrapers.bcb import scrape_recent_publications as scrape_bcb
from scrapers.cvm import scrape_recent_publications as scrape_cvm
from scrapers.cmf import scrape_recent_publications as scrape_cmf
from scrapers.sbs import scrape_recent_publications as scrape_sbs

from scrapers.banxico import download_pdf as download_banxico_pdf
from scrapers.sfc import download_pdf as download_sfc_pdf
from scrapers.banrep import download_pdf as download_banrep_pdf
from scrapers.cnbv import download_pdf as download_cnbv_pdf
from scrapers.bcb import download_pdf as download_bcb_pdf
from scrapers.cvm import download_pdf as download_cvm_pdf
from scrapers.cmf import download_pdf as download_cmf_pdf
from scrapers.sbs import download_pdf as download_sbs_pdf

from utils.pdf_parser import extract_text_from_pdf
from llm.extractor import extract_regulatory_data, generate_morning_digest
from delivery.email_sender import send_digest_email

# Load environment variables (API Key)
load_dotenv()

MOCK_TEXTS = {
    "Banxico": "La Junta de Gobierno del Banco de México ha decidido incrementar el objetivo para la Tasa de Interés Interbancaria a 11.25%, con efectos a partir del 31 de marzo de 2023. Esta decisión impacta directamente las mesas de dinero y derivados.",
    "SFC Colombia": "Circular Externa 015 de 2024. La Superintendencia Financiera de Colombia establece nuevos requisitos para la gestión de riesgos de liquidez. Las entidades vigiladas deberán ajustar sus modelos internos antes del 1 de junio.",
    "Banco de la República (Colombia)": "La Junta Directiva del Banco de la República decidió por unanimidad reducir la tasa de interés de política monetaria en 50 puntos básicos, ubicándola en 11.75%. Esta reducción busca estimular el crecimiento económico mientras se mantiene anclada la inflación.",
    "CNBV (Mexico)": "La Comisión Nacional Bancaria y de Valores emite disposiciones adicionales respecto al coeficiente de cobertura de liquidez (CCL) para instituciones de crédito múltiple. Se exige un reporte diario sobre las salidas de fondos netas a partir del próximo mes.",
    "BCB (Brazil)": "O Comitê de Política Monetária (Copom) do Banco Central do Brasil decidiu reduzir a taxa Selic para 10,50% ao ano. A decisão foi unânime e reflete a consolidação do processo desinflacionário doméstico.",
    "CVM (Brazil)": "A Comissão de Valores Mobiliários (CVM) edita nova instrução que simplifica as regras para a constituição de Fundos de Investimento em Direitos Creditórios (FIDC), abrindo o mercado para investidores de varejo.",
    "CMF (Chile)": "La Comisión para el Mercado Financiero (CMF) aprueba la Norma de Carácter General N° 461, que incorpora temáticas de sostenibilidad (ASG) en la Memoria Anual obligatoria de emisores de valores de oferta pública.",
    "SBS (Peru)": "La Superintendencia de Banca, Seguros y AFP (SBS) modifica el Manual de Contabilidad para Empresas del Sistema Financiero. Se establecen nuevos criterios para la provisión de cartera de créditos comerciales."
}

def process_publications(publications, downloader_func, output_dir="temp_pdfs"):
    os.makedirs(output_dir, exist_ok=True)
    extractions = []
    
    for pub in publications:
        logger.info(f"Processing: {pub['title']} from {pub['regulator']}")
        
        pdf_path = os.path.join(output_dir, pub['url'].split('/')[-1])
        extracted_text = None
        
        # Determine if we should really download or use mock text
        if pub['url'].startswith("mock_"):
            logger.info("Using mock text for MVP demonstration.")
            extracted_text = MOCK_TEXTS.get(pub['regulator'], "Texto de prueba regulatorio.")
        else:
            success = downloader_func(pub['url'], pdf_path)
            if success:
                extracted_text = extract_text_from_pdf(pdf_path)
        
        # If we successfully got text (real or mock), extract data via LLM
        if extracted_text:
            data = extract_regulatory_data(extracted_text, pub['regulator'], pub['date'])
            if data:
                extractions.append(data)
            else:
                logger.error(f"Failed to extract JSON data for {pub['title']}")
        else:
            logger.error(f"No text could be extracted for {pub['title']}")
            
    return extractions

def main():
    logger.info("=== Starting Regulatory Digest Pipeline ===")
    
    is_mock = os.environ.get("MOCK_LLM") == "true"
    if not os.environ.get("GEMINI_API_KEY") and not is_mock:
        logger.error("GEMINI_API_KEY is not set. Please update .env or set MOCK_LLM=true for testing.")
        return

    all_extractions = []
    
    # 1. Scrape Banxico
    logger.info("--- Scraping Banxico ---")
    banxico_data = process_publications(scrape_banxico(), download_banxico_pdf)
    all_extractions.extend(banxico_data)
    
    # 2. Scrape SFC
    logger.info("--- Scraping SFC ---")
    sfc_data = process_publications(scrape_sfc(), download_sfc_pdf)
    all_extractions.extend(sfc_data)

    # 3. Scrape Banrep
    logger.info("--- Scraping Banrep ---")
    banrep_data = process_publications(scrape_banrep(), download_banrep_pdf)
    all_extractions.extend(banrep_data)

    # 4. Scrape CNBV
    logger.info("--- Scraping CNBV ---")
    cnbv_data = process_publications(scrape_cnbv(), download_cnbv_pdf)
    all_extractions.extend(cnbv_data)

    # 5. Scrape BCB
    logger.info("--- Scraping BCB ---")
    bcb_data = process_publications(scrape_bcb(), download_bcb_pdf)
    all_extractions.extend(bcb_data)

    # 6. Scrape CVM
    logger.info("--- Scraping CVM ---")
    cvm_data = process_publications(scrape_cvm(), download_cvm_pdf)
    all_extractions.extend(cvm_data)

    # 7. Scrape CMF
    logger.info("--- Scraping CMF ---")
    cmf_data = process_publications(scrape_cmf(), download_cmf_pdf)
    all_extractions.extend(cmf_data)

    # 8. Scrape SBS
    logger.info("--- Scraping SBS ---")
    sbs_data = process_publications(scrape_sbs(), download_sbs_pdf)
    all_extractions.extend(sbs_data)
    
    if not all_extractions:
        logger.warning("No data extracted today.")
        return
        
    # 3. Save raw extractions
    with open("daily_extractions.json", "w", encoding="utf-8") as f:
        json.dump(all_extractions, f, indent=2, ensure_ascii=False)
    logger.success("Saved JSON extractions to daily_extractions.json")
    
    # 4. Generate Final Digest
    logger.info("--- Generating Morning Digest ---")
    digest_markdown = generate_morning_digest(all_extractions)
    
    if digest_markdown:
        with open("morning_digest.md", "w", encoding="utf-8") as f:
            f.write(digest_markdown)
        logger.success("Saved Morning Digest to morning_digest.md")
        print("\n" + "="*50 + "\nMORNING DIGEST\n" + "="*50 + "\n")
        print(digest_markdown)
        print("\n" + "="*50)
        
        # 5. Email Delivery
        recipient_email = os.environ.get("RECIPIENT_EMAIL")
        if recipient_email:
            logger.info("--- Sending Email ---")
            send_digest_email(digest_markdown, recipient_email)
        else:
            logger.info("RECIPIENT_EMAIL not set in .env. Skipping email delivery.")
            
    else:
        logger.error("Failed to generate digest.")

if __name__ == "__main__":
    main()

import zipfile
import os
import xml.etree.ElementTree as ET

docx_path = 'RESTAURANT.docx'
output_dir = 'extracted_content'
text_output_path = 'restaurant.md'

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

try:
    with zipfile.ZipFile(docx_path, 'r') as zip_ref:
        # 1. Extract Images
        print("Extracting images...")
        for file_info in zip_ref.infolist():
            if file_info.filename.startswith('word/media/'):
                zip_ref.extract(file_info, output_dir)
                print(f"Extracted: {file_info.filename}")
        
        # 2. Extract Text
        print("Extracting text...")
        with zip_ref.open('word/document.xml') as xml_file:
            tree = ET.parse(xml_file)
            root = tree.getroot()
            
            # Namespaces usually used in docx
            ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            
            text_content = []
            # Find all paragraphs
            for paragraph in root.findall('.//w:p', ns):
                para_text = []
                # Find all text runs within paragraph
                for node in paragraph.findall('.//w:t', ns):
                    if node.text:
                        para_text.append(node.text)
                
                if para_text:
                    text_content.append(''.join(para_text))
            
            full_text = '\n\n'.join(text_content)
            
            with open(text_output_path, 'w', encoding='utf-8') as f:
                f.write(full_text)
            
            print(f"Text extracted to {text_output_path}")

except FileNotFoundError:
    print(f"Error: {docx_path} not found.")
except Exception as e:
    print(f"An error occurred: {e}")

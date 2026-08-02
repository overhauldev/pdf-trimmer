from pypdf import PdfReader, PdfWriter
""" My unassisted attempt at doing this.
Not very good,  doesnt consider a plethora of different things
"""

def find_pdf():  
    file_name = input("Input PDF file name") + ".pdf"
    
    try:
        reader = PdfReader(file_name)
        return reader
    except FileNotFoundError:
        print(f"Cant find any pdf file named {file_name}")
        return None



def compare(current_page, next_page):
    text = current_page.extract_text()
    text_2 = next_page.extract_text()
    
    # print(text, "--", text_2)

    
    if text_2.startswith(text):
        # print("Identical Slide!")
        return True
    else:
        # print("Not Identical!")
        return False
        
        
def main():
    reader = None
    while reader == None:
        reader = find_pdf()
    number_of_pages = len(reader.pages)
    # print(number_of_pages) 
    
    current = 0
    writer = PdfWriter()
    
    while current < number_of_pages:
        next = current + 1
        
        while next < number_of_pages:
            # print(current, next)
            
            if compare(reader.pages[current], reader.pages[next]):
                next += 1
            else:
                break
        # print("test ")
        if next - current > 1:
            print(f"Pages {current} to {next} are identical")
            current = next - 1
        
        writer.add_page(reader.pages[current])
        current = next

    with open("output.pdf", "wb") as f:
        writer.write(f)
                
            
main()



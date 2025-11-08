from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Image, Spacer, Paragraph
from reportlab.lib.pagesizes import LETTER
from PIL import Image as PILImage  # Import Pillow Image class
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

import json

def split_groups(n):
    r = n % 4
    if r == 0:
        x, y = n // 4, 0
    elif r == 1:
        x, y = (n - 3) // 4, 1
    elif r == 2:
        x, y = (n - 6) // 4, 2
    else:  # r == 3
        x, y = (n - 3) // 4, 1
    return [3] * y + [4] * x

with open('data.json', 'r') as f:
    data = json.load(f)
mics_per_page = split_groups(len(data["mics"]))

def resize_image(image_path, target_width):
    """
    Resizes an image to fit within the given target width while maintaining the aspect ratio.
    
    Parameters:
    - image_path (str): Path to the image file.
    - target_width (float): The width the image should fit into (e.g., column width).
    
    Returns:
    - Image: A resized Image object for use in Platypus Table.
    """
    if image_path == None:
        return None
    else: 
        # Use Pillow to open the image and get its size
        pil_img = PILImage.open(image_path)
        original_width, original_height = pil_img.size  # Get width and height using Pillow

        # Calculate aspect ratio
        aspect_ratio = original_height / original_width

        # Resize image to fit target width
        new_width = target_width
        new_height = new_width * aspect_ratio

        # Create ReportLab Image object and set the resized dimensions
        img = Image(image_path, new_width, new_height)

        return img


# A4 width and height
width, height = LETTER
styles = getSampleStyleSheet()

########## GENERAL ##########
LEFT_INDENT=35

########## HEADER ##########
HEADER_RGB=(0.25, 1, 1)
PEOPLE_RGB=(1, 1, 0.75)
TITLE_RGB=(0.56, 0.98, 0)
HEADER_WIDTH=width-LEFT_INDENT*2
HEADER_RECT_WIDTH=360
HEADER_RECT_HEIGHT=16

########## MIC ##########
MIC_HEADER_RGB = (1, 0.57, 0)

# Create the PDF document
doc = SimpleDocTemplate("mic_list.pdf", pagesize=LETTER, topMargin=0, bottomMargin=0)
font_16 = ParagraphStyle(name="font_16", parent=styles["Normal"], fontSize=16, leading=24, alignment=1)
font_14 = ParagraphStyle(name="font_14", parent=styles["Normal"], fontSize=14, leading=21, alignment=1)
font_12 = ParagraphStyle(name="font_12", parent=styles["Normal"], fontSize=12, leading=14, alignment=1)

# Table data
header_data = [
    ["MIC LIST"],
    [f"Sound Design by {data['designer']}", Paragraph(data['title'], font_16)],
    [f"Written by {data['playwright']}"],
    [f"Directed by {data['director']}"]
]
# Variable column widths (points)
header_col_widths = [0.6*width, 0.275*width]  # Name, Age, City, Notes
header_row_heights = [0.05*height] + [0.04*height]*3

# Create table
header_table = Table(header_data, colWidths=header_col_widths, rowHeights=header_row_heights)
header_table._argW = header_col_widths

# Style the table
header_table.setStyle(TableStyle([
    ('GRID', (0,0), (-1,-1), 1, (0, 0, 0)),   
    ('FONTSIZE', (0,0), (-1,-1), 16),
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),           # Vertical alignment
    ('ALIGN', (0,0), (-1,-1), 'CENTER'),            # Center-align data cells
    ('LEFTPADDING', (0,0), (-1,-1), 5),             # Add left padding
    ('RIGHTPADDING', (0,0), (-1,-1), 5),            # Add right padding
    # header
    ('BACKGROUND', (0,0), (-1,0), HEADER_RGB),
    ('SPAN', (0,0), (1, 0)),
    # people
    ('BACKGROUND', (0,1), (0,-1), PEOPLE_RGB),
    ('SPAN', (1, 1), (1, -1)),
    # title
    ('BACKGROUND', (1,1), (1,-1), TITLE_RGB),
]))

mics = data['mics']
tables = [Spacer(1, 0.043*height), header_table]
for i in range(len(mics)):
    mic = mics[i]
    mic_data = [
        [resize_image(mic.get('image', None), 0.2125*width), Paragraph(f"MIC #{i+1} - {mic['actor']}", font_12), "", Paragraph(mic['character'], font_12)],
        ["", "Costume Notes", Paragraph(mic['costume'], font_12)],
        ["", "Wig/Hair Notes", Paragraph(mic['hair'], font_12)],
        ["", "Element", mic['element'], Paragraph("Transmitter Location", font_12), mic['transmitterLocation']],
        ["", "Element Color", mic['color'], "Element Location", mic['elementLocation']],
        ["", "Rigging Notes"]
    ]

    mic_col_widths = [0.2125*width, 0.175*width] + [0.1625*width]*3
    mic_row_heights = [0.041*height]*6

    mic_table = Table(mic_data, colWidths=mic_col_widths, rowHeights=mic_row_heights)

    mic_table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, (0, 0, 0)),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),           # Vertical alignment
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),            # Center-align data cells
        ('LEFTPADDING', (0,0), (-1,-1), 5),             # Add left padding
        ('RIGHTPADDING', (0,0), (-1,-1), 5),            # Add right padding
        ('FONTSIZE', (0,0), (-1,-1), 12),
        #pic
        ('SPAN', (0,0), (0,-1)),
        #header
        ('BACKGROUND', (1,0), (-1,0), MIC_HEADER_RGB),
        # actor
        ('SPAN', (1,0), (2,0)),
        # character
        ('SPAN', (3,0), (4,0)),
        # costume
        ('SPAN', (2,1), (-1, 1)),
        # wig
        ('SPAN', (2,2), (-1, 2)),
        # rigging notes
        ('SPAN', (2,5), (-1, 5)),
    ]))
    tables.append(mic_table)

# Build PDF
doc.build(tables)

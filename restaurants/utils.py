import qrcode
from io import BytesIO
from django.core.files import File
from PIL import Image


def generate_table_qr_code(table):
    """
    Masa için QR kod oluşturur ve kaydeder.
    
    Args:
        table: Table model instance
    """
    # Masa için menü URL'i
    menu_url = f"http://localhost:8000{table.get_menu_url()}"
    
    # QR kod oluştur
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(menu_url)
    qr.make(fit=True)
    
    # QR kod görselini oluştur
    img = qr.make_image(fill_color="black", back_color="white")
    
    # BytesIO kullanarak dosyayı kaydet
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    # Dosya adı
    filename = f'table_qr_{table.restaurant.slug}_table_{table.table_number}.png'
    
    # Table modeline kaydet
    table.qr_code.save(filename, File(buffer), save=False)
    buffer.close()
    
    return table.qr_code

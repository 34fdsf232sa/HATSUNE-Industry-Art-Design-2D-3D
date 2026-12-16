"""Export print-size documents from the vector typography. Requires psd-tools."""
from io import BytesIO
from PIL import Image
from psd_tools import PSDImage
from psd_tools.psd.image_resources import ImageResource, ResoulutionInfo
from psd_tools.constants import Resource
from build import OUT, prepare_fonts, plan, artwork, focus, fitz, records


def proof(pad):
    label = 'Pad_900x400' if pad else 'Brick_160x90'
    size = (10866,4961) if pad else (1961,1134)
    h, layout, _ = plan(pad)
    psd = PSDImage.new('RGB',size, color=(0,0,0))
    key = Resource.RESOLUTION_INFO
    psd.image_resources[key] = ImageResource(key=key, data=ResoulutionInfo(300<<16,1,2,300<<16,1,2))
    psd.create_pixel_layer(Image.new('RGB',size,'black'),name='Black')
    teams = {row['team'] for row in records}
    layers = {
        'Schools':[item for item in layout[:-2] if item[0] not in teams and item[0] not in focus],
        'Teams':[item for item in layout[:-2] if item[0] in teams and item[0] not in focus],
        'Hatsune Heavy + Tianyue':[item for item in layout[:-2] if item[0] in focus],
        'Headline CN':layout[-2:-1],
        'Subtitle EN':layout[-1:],
    }
    if not pad:
        layers['White ink - type only']=[(*item[:4],(255,255,255)) for item in layout]
    for title,items in layers.items():
        with fitz.open(stream=artwork(pad,h,items,'Clear'),filetype='pdf') as doc:
            page=doc[0]
            matrix=fitz.Matrix((size[0]-.0001)/page.rect.width,(size[1]-.0001)/page.rect.height)
            pix=page.get_pixmap(matrix=matrix,alpha=True)
            assert (pix.width,pix.height)==size
            with Image.open(BytesIO(pix.tobytes('png'))) as data:
                box=data.getbbox()
                layer=psd.create_pixel_layer(data.crop(box),name=title,top=box[1],left=box[0])
                layer.visible=not title.startswith('White')
            del pix
    with fitz.open(OUT/(label+'_Black.pdf')) as doc:
        pix=doc[0].get_pixmap(matrix=matrix)
        pix.set_dpi(300,300)
        path=OUT/(label+'_300dpi.png')
        pix.save(path)
    # Use the PDF render as the compatibility preview instead of allocating a full float compositor.
    with Image.open(path) as data:
        psd._record.image_data.set_data([channel.tobytes() for channel in data.split()],psd._record.header)
    target=OUT/(label+'.psd')
    with target.open('wb') as handle:
        psd._record.write(handle)
    checked=PSDImage.open(target)
    assert checked.size==size and len(checked)==len(layers)+1
    assert checked.image_resources.get_data(key).horizontal==300<<16
    assert checked.topil().tobytes()==Image.open(path).tobytes()
    print(target.name,checked.size,[(layer.name,layer.visible) for layer in checked],flush=True)

if __name__=='__main__':
    prepare_fonts()
    proof(False)
    proof(True)

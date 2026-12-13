import sys, zipfile, re
src, dst = sys.argv[1], sys.argv[2]
zin = zipfile.ZipFile(src)
zout = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
for it in zin.infolist():
    n = it.filename
    if n.startswith('theme/theme/themeManager') or n.startswith('theme/theme/_rels/themeManager') or n.startswith('docMetadata') or 'auxiliaryTheme' in n or n.endswith('themeThumbnail.jpeg'):
        continue
    data = zin.read(n)
    if n == '[Content_Types].xml':
        s = data.decode()
        s = re.sub(r'<Override PartName="/theme/theme/themeManager.xml"[^>]*/>', '', s)
        s = re.sub(r'<Override PartName="/docMetadata/LabelInfo.xml"[^>]*/>', '', s)
        s = s.replace('PartName="/theme/', 'PartName="/ppt/')
        s = s.replace('</Types>', '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>')
        data = s.encode()
    elif n == '_rels/.rels':
        data = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail" Target="docProps/thumbnail.jpeg"/>'
                '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>').encode()
    elif n == 'theme/_rels/presentation.xml.rels':
        data = data.decode().replace('</Relationships>', '<Relationship Id="rId99" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/></Relationships>').encode()
    if n.startswith('theme/'):
        n = 'ppt/' + n[len('theme/'):]
    zout.writestr(n, data)
zout.writestr('docProps/core.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>Unfinished</dc:title></cp:coreProperties>')
zout.close()

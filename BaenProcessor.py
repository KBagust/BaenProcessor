import zipfile
import glob
import xml
import xml.etree.ElementTree as etree
import os
import re

def isOPFFile( file ):
    return file.endswith( ".opf" )

def processCreator( creator ):
    authorList = creator.replace( " and ", ", " ).replace( " & ", ", " ).split( ", ")
    nameList = authorList[ : 2 ]
    return ", ".join( nameList )

def processOPFDocument( document ):
    # Scan the elements. Make list of elements to remove, process metadata element.
    items = []
    title = ""
    author = ""
    isbn = ""
    for child in document:
        if ( child.tag.endswith( "manifest" ) or child.tag.endswith( "spine" ) or child.tag.endswith( "guide" )):
            items.append( child.tag )
        else:
            if child.tag.endswith( "metadata" ):
                for item in child:
                    if item.tag.endswith( "dc-metadata" ):
                        for item2 in item:
                            if item2.tag.endswith( "Title" ): 
#                                print( item2.text )
                                title = item2.text
                            if item2.tag.endswith( "Creator" ): 
                                author = processCreator( item2.attrib[ 'file-as' ] )
                            if item2.tag.endswith( "Identifier" ):
                                if item2.attrib[ 'scheme' ] == "ISBN":
                                    if not item2.text is None:
                                        print( item2.text.replace( "-", "" ))
                                        isbn = item2.text.replace( "-", "" )
                                    else:
                                        print( item2, item2.attrib )
                                if item2.attrib[ 'scheme' ] == "EISBN-Trade":
                                    if not item2.text is None:
                                        print( item2.text.replace( "-", "" ))
                                        isbn = item2.text.replace( "-", "" )
                                    else:
                                        print( item2, item2.attrib )


#                            if item2.text != None:
#                                print( item2.tag, '"' + item2.text + '"' )
#                            else:
#                                print( item2.tag, '""' )

#                print()
#                print( '"' + author + '"', '"' + title + '"' )
#                print()
#                print( child.text )
#                print()

# Remove unwanted elements, not done in previous loop as it will skip an item after removing current item.
    for item in items:
        document.remove( document.find( item ))

#                if author == "" or title == "":
    authorDirectory = "./output/" + author
    if not os.path.isdir( authorDirectory ):
        os.makedirs( authorDirectory )
    fullDirectory = authorDirectory + "/" + title
    if not os.path.isdir( fullDirectory ):
        os.makedirs( fullDirectory )
    with open( fullDirectory + "/" + title + ".opf", "w" ) as file:
#                    document.write( file, encoding='unicode');
        file.write( etree.tostring( document, encoding='unicode' ))

#                for tag in doc.findall( "manifest" ):
#                    print( "Removing from doc " + tag )
#                    doc.remove( tag )
#    print()
#    print( etree.tostring( document, encoding='unicode' ))
#    print()
    return fullDirectory + "/" + title, isbn

def loadOPFFromString( content, file ):
    try:
        content = content.replace( bytes([0xa0]), bytes([32])).replace( bytes([0xc2]), bytes([32])).replace( bytes([0xa9]), bytes([32]))

        opfString = content.decode()
        opfString = re.sub( '[^</]dc:Language>', '<dc:Language>', opfString )
        opfString = re.sub( ' [&] ', ' and ', opfString )
        opfString = re.sub( '<br>', ', ', opfString )

        repeat = opfString.find( '</package><?xml ' )
        if not -1 == repeat:
#            print( "Found ", repeat, " in " + file )
            opfString = opfString[ : repeat + 10 ]

        return etree.fromstring( opfString )
    except xml.etree.ElementTree.ParseError as inst:
        print( "Exception loading file " + file )
        print( inst )
        print( opfString )
        exit()
    except UnicodeDecodeError as inst:
        print( "Exception loading file " + file )
        print( inst )
        print( content[ 1141: 1161 ] )
        exit()

def processOPF( bookfile, file ):
    content = zip_ref.read( bookfile )
    doc = loadOPFFromString( content, file )
    if not doc is None:
        return processOPFDocument( doc )


fileMap = {}

def cleanupFilename( filename ):
    return filename .replace( "-", "_" ).replace( "'", "" ).replace( ".", "" ).replace( "&", "and" ).lower()


#for file in glob.glob( "*.zip" ):
#    print( "Scanning " + file )
##    try:
#    with zipfile.ZipFile( file = "./" + file, mode = "r" ) as zip_ref:
#        for bookfile in zip_ref.namelist():
#            print( "Excracting " + bookfile + " from " + file )
#            zip_ref.extract( bookfile, path = "./working" )

#    except Exception as inst:
#        print( type( inst ))
#        print( inst.args )
#        print( inst )
#    zip_ref.printdir()


for file in glob.glob( "./working/H_*.zip" ):
    name = file.removeprefix( "./working/H_" ).removesuffix( ".zip" )
#    print( "Processing " + file + " - " + name )
    with zipfile.ZipFile( file = file, mode = "r" ) as zip_ref:
        for bookfile in filter( isOPFFile, zip_ref.namelist()):
            resultPath, isbn = processOPF( bookfile, file )
            if not resultPath is None:
#                print( "OPF file " + bookfile + " - " + resultPath ) 
                fileMap[ cleanupFilename( name )] = resultPath
                print( "Adding mapping " + cleanupFilename( name ) + " to " + resultPath )
                if not isbn == "":
                    print( "Adding mapping " + isbn + " to " + resultPath )
                    fileMap[ isbn ] = resultPath
            else:
                print( "OPF file " + bookfile + " - Missing" )
#print( fileMap )

for key in fileMap:
    print( "'" + key + "': ''" + fileMap[ key ] + "'" )


for file in os.listdir( "./working/" ):
    filename, file_extension = os.path.splitext( file )
    source = "./working/" + file

    match ( file_extension ):
        case ".zip":
            strippedFilename = cleanupFilename( filename.removeprefix( "H_" ))
            if strippedFilename in fileMap:
                destination = fileMap[ strippedFilename ] + " (HTML)" + file_extension
#                print( "Moving " + source + " to " + destination )
            else:
                print( "Skipping", file, filename, file_extension, strippedFilename )
#            print( "Zip " + filename )

        case _:
            lc_filename = cleanupFilename( filename )
            if lc_filename in fileMap:
                destination = fileMap[ lc_filename ] + file_extension
#                print( "Moving " + source + " to " + destination )
#            else:
#                print( "Skipping", file, filename, file_extension, lc_filename )


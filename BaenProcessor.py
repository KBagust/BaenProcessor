import zipfile
import glob
import xml
import xml.etree.ElementTree as etree
import os
import re

class BookInfo:
    def __init__( self, name ):
        self.title = ""
        self.author = ""
        self.isbns = []
        self.name = cleanupFilename( name )

#    def setName( self, name ):
#        self.name = cleanupFilename( name )

    def hasFullPath( self ):
        return self.title != "" and self.author != ""

    def hasIsbn( self ):
        return self.isbns

    def getName( self ):
        return self.name

    def getAuthorDirectory( self ):
        return "./output/" + self.author

    def getFullDirectory( self ):
        return self.getAuthorDirectory() + "/" + self.title

    def createDirectories( self ):
        authorDirectory = self.getAuthorDirectory()
        if not os.path.isdir( authorDirectory ):
            os.makedirs( authorDirectory )

        fullDirectory = self.getFullDirectory()
        if not os.path.isdir( fullDirectory ):
            os.makedirs( fullDirectory )
        

def isOPFFile( file ):
    return file.endswith( ".opf" )

def isTOC( file ):
    return file.endswith( "_toc.htm" )

def processCreator( creator ):
    authorList = creator.replace( " and ", ", " ).replace( " & ", ", " ).split( ", ")
    nameList = authorList[ : 2 ]
    return ", ".join( nameList )

def processOPFDocument( document, name ):
    # Scan the elements. Make list of elements to remove, process metadata element.
    bookInfo = BookInfo( name )
    items = []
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
                                bookInfo.title = item2.text
                            if item2.tag.endswith( "Creator" ): 
                                bookInfo.author = processCreator( item2.attrib[ 'file-as' ] )
                            if item2.tag.endswith( "Identifier" ):
                                if item2.attrib[ 'scheme' ] == "ISBN" or item2.attrib[ 'scheme' ] == "EISBN-Trade" or item2.attrib[ 'scheme' ] == "ISBN10-Trade" or item2.attrib[ 'scheme' ] == "ISBN13-Trade":
                                    if not item2.text is None:
                                        isbn = item2.text.replace( "-", "" )
                                        print( isbn )
                                        bookInfo.isbns.append( isbn )
                                    else:
                                        print( item2, item2.attrib )

# Remove unwanted elements, not done in previous loop as it will skip an item after removing current item.
    for item in items:
        document.remove( document.find( item ))

    bookInfo.createDirectories()

    return bookInfo

def loadOPFFromString( content, file ):
    try:
        # Fix known issues with older OPF files        
        content = content.replace( bytes([0xa0]), bytes([32])).replace( bytes([0xc2]), bytes([32])).replace( bytes([0xa9]), bytes([32]))

        opfString = content.decode()

        # Fix known issues with older OPF files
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

def processOPF( bookfile, file, name ):
    content = zip_ref.read( bookfile )
    doc = loadOPFFromString( content, file )
    if not doc is None:
        return processOPFDocument( doc, name )


books = []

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
            bookInfo = processOPF( bookfile, file, name )
            books.append( bookInfo )

        if not bookInfo.hasIsbn():
            for bookfile in filter( isTOC, zip_ref.namelist()):
                print( "ISBN from file", bookfile.removesuffix( "_toc.htm" ))

# Produce map from list of books
fileMap = {}
for bookInfo in books:
    if bookInfo.hasFullPath():
#                print( "OPF file " + bookfile + " - " + resultPath ) 
        fileMap[ bookInfo.name ] = bookInfo
        print( "Adding mapping " + bookInfo.name + " to " + bookInfo.getFullDirectory())
        for isbn in bookInfo.isbns:
            print( "Adding mapping " + isbn + " to " + bookInfo.getFullDirectory())
            fileMap[ isbn ] = bookInfo
    else:
        print( "OPF file " + bookfile + " - Missing" )
#print( fileMap )


for key in fileMap:
    print( "'" + key + "': ''" + fileMap[ key ].getFullDirectory() + "'" )


for file in os.listdir( "./working/" ):
    filename, file_extension = os.path.splitext( file )
    source = "./working/" + file

    match ( file_extension ):
        case ".zip":
            strippedFilename = cleanupFilename( filename.removeprefix( "H_" ))
            if strippedFilename in fileMap:
                destination = fileMap[ strippedFilename ].getFullDirectory() + " (HTML)" + file_extension
#                print( "Moving " + source + " to " + destination )
            else:
                print( "Skipping", file, filename, file_extension, strippedFilename )
#            print( "Zip " + filename )

        case _:
            lc_filename = cleanupFilename( filename )
            if lc_filename in fileMap:
                destination = fileMap[ lc_filename ].getFullDirectory() + file_extension
#                print( "Moving " + source + " to " + destination )
#            else:
#                print( "Skipping", file, filename, file_extension, lc_filename )


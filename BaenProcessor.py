import os

for file in os.listdir( "." ):
    if not file.startswith( "." ) and os.path.isfile( file ) and not file.endswith( ".py" ) and not file.endswith( ".zip" ):
        directory = os.path.splitext( file )[ 0 ]
        if not os.path.isdir( directory ):
            os.makedirs( directory )
        os.rename( file, directory + "/" +  file )
        print( directory + "/" + file )


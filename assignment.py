import psycopg2
import csv
from datetime import datetime

info = input("Please input the wrong table and target table(format: XXXXXXX:YYYYYYY):").strip()
    
infoList = info.split(":")

try:
    tableCatalog = "clinic"
    #tableName = "listings_listing"

    CSV_FILE_PATH = "output_data.csv"
    
    dummyStr = "d"
    dummyDight = 1
    dummyBoolean = 'f'
    dummyDate = "2000-01-01"
    dummyDatetimeWithoutTimeZone = "2000-01-01 00:00:00.000000"
    dummyDatetimeTimeZone = "2000-01-01 00:00:00.000000+08"

    connection = psycopg2.connect(
        database=tableCatalog,
        user="postgres",
        password="1234",
        host="127.0.0.1",
        port=5432 # Default PostgreSQL port is 5432
    )
    #print("Connection successful!")
    
    # Create a cursor object to execute SQL queries
    cursor = connection.cursor()





    sql_query = "COPY (SELECT * FROM " + infoList[0] + ") TO STDOUT WITH CSV HEADER"

    # Open the local file in write mode
    with open(CSV_FILE_PATH, 'w') as f:
        # Use copy_expert to stream the data directly to the file
        cursor.copy_expert(sql_query, f)







    query = "SELECT column_name, data_type, is_nullable, column_default, character_maximum_length, numeric_scale, numeric_precision FROM information_schema.columns WHERE table_catalog='" + tableCatalog + "' and table_name = '" + infoList[1] + "';"

    cursor.execute(query)
    orgTable_list = cursor.fetchall()
    
    #print(orgTable_list)
    
    orgTable_dict = {}
    
    for orgTable_row in orgTable_list:
        orgTable_dict[orgTable_row[0]] = orgTable_row
        
    #print(orgTable_dict)
    
    csvNewTitle_list = []
    csvCheckedTitle_list = []
    
    csvNewList_list = []




    with open(CSV_FILE_PATH, mode='r') as file:
        csv_list = csv.reader(file, delimiter=',')
        line_count = 0
        for index, csv_row in enumerate(csv_list):
            if index == 0:
                for csv_col in csv_row:
                    if orgTable_dict.get(csv_col) is not None:
                        csvNewTitle_list.append(csv_col)
                        csvCheckedTitle_list.append(csv_col)
                    else:
                        csvCheckedTitle_list.append("XXX")            
            else:
                col_count = 0
                csvNew_list = []
                
                for csv_col in csv_row:
                    if csvCheckedTitle_list[col_count] != "XXX":
                        newcsv_col = csv_col
                        orgCol_list = orgTable_dict[csvCheckedTitle_list[col_count]]
                        
                        if "char" in orgCol_list[1] or "text" in orgCol_list[1]:
                            if csv_col == '':
                                if orgCol_list[2] == "NO":
                                    newcsv_col = dummyStr
                                    print("Line ", index + 1, " Column ", col_count, ": replaced dummy string")
                            if orgCol_list[4] is not None and len(csv_col) > orgCol_list[4]:
                                newcsv_col = csv_col[0:orgCol_list[4]]
                                print("Line ", index + 1, " Column ", col_count, ": updated length of field")
                            
                        if "int" in orgCol_list[1]:
                            if csv_col == '':
                                newcsv_col = dummyDight+1

                            try:
                                if type(int(csv_col)) is not int:
                                    if orgCol_list[2] == "NO":
                                        newcsv_col = dummyDight
                                        print("Line ", index + 1, " Column ", col_count, ": replaced dummy digit")
                                    else:
                                        newcsv_col = None
                                        print("Line ", index + 1, " Column ", col_count, ": replaced empty")
                            except ValueError:
                                newcsv_col = dummyDight
                        
                        if "numeric" in orgCol_list[1]:
                            if csv_col is None:
                                newcsv_col = dummyDight
                                print("Line ", index + 1, " Column ", col_count, ": replaced dummy digit")
                            
                            try:
                                if type(float(csv_col)) is not float:
                                    if orgCol_list[2] == "NO":
                                        newcsv_col = dummyDight
                                    else:
                                        newcsv_col = None
                                else:
                                    csvStr_col = str(csv_col)
                                    csvStr_list = csvStr_col.split(".")
                                    #To be continue#
                                    if orgCol_list[6] is not None:
                                        if (len(csvStr_list[0]) > orgCol_list[6]):
                                            csvStr_list[0] = csvStr_list[0][orgCol_list[6] * -1:-1]
                                    if orgCol_list[7] is not None:
                                        if (len(csvStr_list[1]) > orgCol_list[7]):
                                            csvStr_list[1] = csvStr_list[1][0:orgCol_list[7]]
                                    newcsv_col = csvStr_col[0] + "." + csvStr_col[1]
                            except ValueError:
                                newcsv_col = dummyDight
                                print("Line ", index + 1, " Column ", col_count, ": replaced dummy digit")

                        if "boolean" == orgCol_list[1]:
                            if csv_col == '':
                                if orgCol_list[2] == "NO":
                                    newcsv_col = dummyBoolean
                                    print("Line ", index + 1, " Column ", col_count, ": replaced dummy boolean")
                            else:
                                if csv_col != 't' and csv_col != 'f':
                                    newcsv_col = dummyBoolean
                                    print("Line ", index + 1, " Column ", col_count, ": replaced dummy boolean")     

                        if "date" == orgCol_list[1]:
                            try:
                                if csv_col == '':
                                    if orgCol_list[2] == "NO":
                                        newcsv_col = dummyDate
                                        print("Line ", index + 1, " Column ", col_count, ": replaced dummy date")
                                else:
                                    if len(newcsv_col) == 10:
                                        datetime.strptime(csv_col, "%Y-%m-%d")
                                    else:
                                        newcsv_col = dummyDate
                                        print("Line ", index + 1, " Column ", col_count, ": replaced dummy date")
                            except ValueError:
                                newcsv_col = dummyDate
                                print("Line ", index + 1, " Column " + col_count, ": replaced dummy date")


                        if "timestamp without time zone" == orgCol_list[1]:
                            try:
                                if csv_col == '':
                                    if orgCol_list[2] == "NO":
                                        newcsv_col = dummyDatetimeWithoutTimeZone
                                        print("Line ", index + 1, " Column ", col_count, ": replaced dummy date without timezone")
                            except ValueError:
                                newcsv_col = dummyDatetimeWithoutTimeZone
                                print("Line ", index + 1, " Column ", col_count, ": replaced dummy date without timezone")

                        if "timestamp with time zone" == orgCol_list[1]:
                            try:
                                if csv_col == '':
                                    newcsv_col = dummyDatetimeTimeZone
                                    print("Line ", index + 1, " Column ", col_count, ": replaced dummy date with timezone")
                            except ValueError:
                                newcsv_col = dummyDatetimeTimeZone
                                print("Line ", index + 1, " Column ", col_count, ": replaced dummy date with timezone")

                        csvNew_list.append(newcsv_col)
                        
                    col_count += 1
                    
                csvNewList_list.append(csvNew_list)

        #print('csvNewList_list', csvNewList_list)                 
        #print('csvNewTitle_list', csvNewTitle_list)        
    
    
    
##########################################################
    newTitle = ""

    for index, csvNewTitle in enumerate(csvNewTitle_list):
        if index != len(csvNewTitle_list) - 1:
            newTitle += csvNewTitle + ","
        else:
            newTitle += csvNewTitle

    #print("newTitle:" + newTitle)
    
    for csvNewList in csvNewList_list:
        newData = ""
        
        for index2, csvNew in enumerate(csvNewList):
            if "char" in orgTable_dict[csvNewTitle_list[index2]][1] or "text" in orgTable_dict[csvNewTitle_list[index2]][1] or "timestamp" in orgTable_dict[csvNewTitle_list[index2]][1] or "date" in orgTable_dict[csvNewTitle_list[index2]][1] or "timestamp" in orgTable_dict[csvNewTitle_list[index2]][1]:
                #print('test1')
                if index2 != len(csvNewList) - 1:
                    newData += "'" + str(csvNew) + "',"
                else:
                    newData += "'" + str(csvNew) + "'"
            else:
                if "boolean" in orgTable_dict[csvNewTitle_list[index2]][1]:
                    strTrue = 'TRUE'
                    strFalse = 'FALSE'
                    if index2 != len(csvNewList) - 1:
                        if csvNew == 't':
                            newData += strTrue + ","
                        else:

                            newData += strFalse + ","
                    else:
                        if csvNew == 't':
                            newData += strTrue
                        else:
                            newData += strFalse

                else:
                    if index2 != len(csvNewList) - 1:
                        newData += str(csvNew) + ","
                    else:
                        newData += str(csvNew)
        
            #print("newDate:" + newData)
        
            insert_query = "INSERT INTO " + infoList[1] + "(" + newTitle + ") VALUES(" + newData + ")"
        
            #print(insert_query)
        
        cursor.execute(insert_query)
        connection.commit()

except (Exception, psycopg2.DatabaseError) as error:
    print(f"An error occurred: {error}")

finally:
    # Close the connection and cursor when done
    if connection:
        cursor.close()
        connection.close()
        #print("Database connection closed.")
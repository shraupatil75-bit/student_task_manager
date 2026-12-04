import mysql.connector

def get_database_connection():

    connection = mysql.connector.connect(

        host = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
        user = "g8zx9s3GaiNo1.root",
        password = "R99iAnwD4F2qFzJx",
        database = "student_task_manager",
        port="4000"
    )

    return connection
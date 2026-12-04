from sqlite3 import Cursor

from flask import Flask,render_template, request, redirect, session

from db_config import get_database_connection

app = Flask(__name__)

app.secret_key = 'student_task_manager'
#Dashboard (Home page)
@app.route('/')
def home():
    #create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor()

    #-----------------------------------
    #Total Students
    #-----------------------------------

    cursor.execute(
        "SELECT COUNT(*)FROM students"
    )

    total_students=cursor.fetchone()[0]
    #-----------------------------------
    #Total tasks
    #-----------------------------------
    cursor.execute(
            "SELECT COUNT(*)FROM student_task"
        )
    total_tasks=cursor.fetchone()[0]
    #-----------------------------------
    #Total attendance
    #-----------------------------------
    cursor.execute(
                "SELECT COUNT(*)FROM student_task"
            )
    total_attendance=cursor.fetchone()[0]
    #-----------------------------------
    #Total assignments
    #-----------------------------------

    cursor.execute(
                    "SELECT COUNT(*)FROM student_task"
                )
    total_assignments=cursor.fetchone()[0]



    cursor.close()

    connection.close()

    #Load dashboard page

    return render_template(
        'index.html',
        total_students=total_students,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignments=total_assignments
    )



#Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():
  if request.method == 'POST':

    username = request.form['username']
    password = request.form['password']

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT * FROM users
        WHERE username = %s AND password = %s
    """

    cursor.execute(query, (username, password))

    user = cursor.fetchone()

    cursor.close()

    connection.close()

    # Check if user is authenticated
    if user:

        session['user_id'] = user['user_id']
        session['full_name'] = user['full_name']

        # if user present in session redirect to the dashboard
        return redirect('/')

    else:

        return render_template(
            'login.html',
            error='Invalid Username or Password'
        )
    
  return render_template(
  'login.html',
   error=None
)



#Logout Route
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')


# Add Students Page
@app.route('/add_student/', methods=['GET', 'POST'])
def add_student():

      # check
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        course_name = request.form['course_name']
        email = request.form['email']

        connection = get_database_connection()

        cursor = connection.cursor()

        query = """INSERT INTO student (first_name, last_name, gender, mobile_number, course_name, email,admission_date) VALUES (%s, %s, %s, %s, %s, %s, CURDATE())"""

        cursor.execute(query, (first_name, last_name, gender, mobile_number, course_name, email))

        connection.commit()

        cursor.close()

        connection.close()

        return redirect('/student')

    return render_template(
        'add_student.html'
    )

#Student Page
@app.route('/student')
def students():

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    query= "SELECT * FROM student"

    cursor.execute(query)

    student_list = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
        'student.html',
        students=student_list

    )

#Edit Student Page
@app.route('/edit_student/<int:student_id>', methods=['GET','POST'])
def edit_student(student_id):

    #Connection 
    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']


        query = """
            UPDATE student
            SET
                first_name = %s,
                last_name = %s,
                gender = %s,
                mobile_number = %s,
                email = %s,
                course_name = %s

                WHERE student_id = %s

        """
        #

        cursor.execute(
            query,
            (
                first_name, 
                last_name, 
                gender, 
                mobile_number, 
                email, 
                course_name,
                student_id
        )
    )

        connection.commit()

        cursor.close()

        connection.close()


        return redirect('/student')

    query = """
        SELECT * FROM student WHERE student_id = %s

"""
    cursor.execute(query, (student_id,))

    student = cursor.fetchone()

    cursor.close()

    connection.close()
    return render_template(
        'edit_student.html',
        student = student
    )

#Delete Student
@app.route('/delete_student/<int:student_id>')
def delete_student(student_id):

    #Create database connection
    connection = get_database_connection()

    #Create cursor object
    cursor = connection.cursor()

    #SQL Delete query
    query=""" 
         DELETE FROM student
         WHERE student_id=%s
    """

    #Execute query
    cursor.execute(query,(student_id,)) 

    #Save changes
    connection.commit()

    #Close database connection
    cursor.close()

    connection.close()

    #Redirect to student list page
    return redirect('/student')

#attendance page
@app.route('/attendance',methods=['GET','POST'])
def attendance():
    #create database connection

    connection=get_database_connection()

    #create cursor object

    cursor=connection.cursor(dictionary=True)

    #store attendance details in the table

    if request.method == 'POST':

        #get form data

        student_id=request.form['student_id']
        attendance_date= request.form['attendance_date']
        attendance_status=request.form['attendance_status']
        remarks=request.form['remarks']

        #SQL Insert query to add attendance details

        query="""
            INSERT INTO attendance
            (
                student_id,
                attendance_date,
                attendance_status,
                remarks
            )
            VALUES
            (%s,%s,%s,%s)
            """
            #Execute query
        cursor.execute(
            query,
            (
                student_id,
                attendance_date,
                attendance_status,
                remarks

            )
        )

        #save changes
        connection.commit()
        return redirect('/attendance_report')

    #Fetch all students names in the select student element
    query="""
        SELECT*FROM  student
        ORDER BY first_name ASC 
    """
    #Execute query
    cursor.execute(query)

    #fetch student
    student_list=cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    #Load page
    return render_template(
        'attendance.html',
        students=student_list
    )


#attendance report page
@app.route('/attendance_report')
def attendance_report():

    #create database connection

    connection=get_database_connection()

    #create cursor object
    cursor= connection.cursor(dictionary=True)

    #SQL query with INNER JOIN
    query ="""
        SELECT

            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remarks,

            student.first_name,
            student.last_name,
            student.course_name

        FROM attendance

        INNER JOIN student
            ON attendance.student_id=student.student_id
        ORDER BY attendance.attendance_id DESC
    """

    #Execute query
    cursor.execute(query)

    #Fetch records
    attendance_list=cursor.fetchall()

    #close connection
    cursor.close()
    connection.close()

    #Load report page
    return  render_template(
        'attendance_report.html',
        attendance_records=attendance_list
    )

#Add Task Page
@app.route ("/add_task" ,methods=['GET','POST'])
def add_task():

    # Save Task
    if request.method =='POST':

        #Get Form data
        task_name = request.form['task_name']
        takk_description= request.form['task_description']
        due_date=request.form['due_date']
        maximum_marks=request.form['maximum_marks']

        #Create database connection
        connection = get_database_connection()

        #create cursor object
        Cursor =connection.cursor()

        #SQL insert query
        query ="""
            INSERT INTO tasks
            (
                task_name,
                task_description,
                due_date,
                maximum_marks
            )
            values
            (%s,%s,%s,%s)
        """
        #Execute query
        Cursor.execute(
            query,
            (
                task_name,
                takk_description,
                due_date,
                maximum_marks
            )
        )    
        connection.commit()

        #close connection
        Cursor.close()
        connection.close()

        #redirect to the tasks

        return redirect('/tasks')
    return render_template('add_task.html')

#tasks page
@app.route('/tasks')
def tasks():

    #create database connection
    connection=get_database_connection()

    Cursor=connection.cursor(dictionary=True)

    query="""
        select*from tasks
        ORDER BY task_id DESC
    """
    #EXECUTE QUERY
    Cursor.execute(query)

    #fetch tasks
    task_list =Cursor.fetchall()

    #close connection
    Cursor.close()

    connection.close()

    #load tasks list page
    return render_template(
        'tasks.html',
        tasks=task_list
    )  

#Assign Task to the student
@app.route('/assign_task' ,methods=['GET','POST'])
def assign_task():

    #create database connection
    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    #save assignment
    if request.method == 'POST':

        #GET form data
        student_id = request.form['student_id']
        task_id = request.form['task_id']
        submission_status = request.form['submission_status']
        marks_obtained = request.form['marks_obtained']
        remarks = request.form['remarks']

        #SQL INSERT query
        query ="""
            INSERT INTO student_tasks
            (
            student_id,
            submission_status,
            marks_obtained,
            remarks,
            submission_date
             
            )
            VALUES
            (%s, %s, %s, %s, %s, CURDATE())
        """

        cursor.execute(
        query,
        (
            student_id,
            task_id,
            submission_status,
            marks_obtained,
            remarks
        )  
    )
        connection.commit()

        return redirect('/student_task')

    
    # FETCH STUDENTS
    cursor.execute("""
        SELECT * FROM student
        ORDER BY first_name ASC
    """)

    student_list = cursor.fetchall()

    # FETCH TASKS
    cursor.execute("""
        SELECT * FROM tasks
        ORDER BY task_name ASC
    """)

    task_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'assign_task.html',
        students=student_list,
        tasks=task_list
    )

# Student Task Report

@app.route('/student_tasks')
def student_tasks():

    connection =get_database_connection()

    cursor =connection.cursor()

    # SQL query with multiple joins
    query="""
        select
            student_tasks.student_task_id,
            student_tasks.submission_status,
            student_tasks.marks_obtained,
            student_tasks.submission_date,
            student_tasks.remarks,

            student.first_name,
            student.last_name,

            tasks.task_name,
            tasks.maximum_marks

        FROM student_tasks

        INNER JOIN student
            ON student_tasks.student_id= student.student_id


        INNER JOIN tasks
            ON student_tasks.task_id=tasks.task_id
        ORDER BY student_tasks.student_task_id DESC 
    """  
    cursor.execute(query)

    task_records=cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
        'student_tasks.html',
        task_records=task_records
    )   

#attendance summary Report
@app.route('/attendance_summary')
def attendance_summary():
    #Create    database connection  
    connection = get_database_connection()

    #Create database  object
    Cursor=connection.cursor(dictionary=True)
    #SQL summary query for attendance with aggregate functions
    query = """
            SELECT
        
            attendance_date,

            COUNT(attendance_id) AS total_records,
            SUM(
                CASE
                    WHEN attendance_status = 'present'
                    THEN 1
                    ELSE 0
                END
        
            ) AS total_present,

            SUM(
                CASE
                WHEN attendance_status = 'absent'
                THEN 1
                ELSE 0
                END
                    
                ) AS total_absent,
            
            SUM(
                CASE
                WHEN attendance_status = 'leave'
                THEN 1
                ELSE 0
                END
                    
                ) AS total_leave

            FROM attendance 
            GROUP BY attendance_date
            ORDER BY attendance_date DESC 
    """

    Cursor.execute(query)

    attendance_summary_records=Cursor.fetchall()

    Cursor.close()

    connection.close()


    return render_template(
        'attendance_summary.html',
        attendance_summary_records=attendance_summary_records
    )

#student Performance Report
@app.route('/performance_report')
def performance_report():
    #create database connection
    connection=get_database_connection()

    cursor=connection.cursor(dictionary=True)

    #SQL query with GROUP BY and aggregate functions
    query="""
    SELECT

        student.student_id,
        student.first_name,
        student.last_name,
        student.course_name,

        COUNT(student_tasks.student_task_id)AS total_tasks,

        SUM(student_tasks.marks_obtained)AS total_marks,

        AVG(student_tasks.marks_obtained)AS average_marks,

        SUM(
            CASE
                WHEN submission_status='Submitted'
                THEN 1
                ELSE 0
            END
        ) AS submitted_tasks

        FROM student

        LEFT JOIN student_tasks
            ON student.student_id=student_tasks.student_id
        GROUP BY
        
            student.student_id,
            student.first_name,
            student.last_name,
            student.course_name

        ORDER BY total_marks DESC
        
    """
    cursor.execute(query)
    #fetch report

    performance_records=cursor.fetchall()
    cursor.close()
    connection.close()

    return render_template(
        'performance_report.html',
        performance_records=performance_records
    )

if __name__ == '__main__':
    
    app.run(debug=True)
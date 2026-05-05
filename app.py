

from flask import Flask, redirect, url_for,render_template,request,flash,session,send_file
from flask_session import Session
from otp import genotp
from cmail import sendmail
from stoken import endata,dndata
import mysql.connector
from mysql.connector import (connection)
from io import BytesIO
import re
import flask_excel as excel
mydb=connection.MySQLConnection(host='localhost',user='root',password='ammu1234@',db='snmprj')
app=Flask('__name__')
app.config['SESSION_TYPE']='filesystem'
app.secret_key='codegnan123'
excel.init_excel(app)
Session(app)
@app.route('/')
def index():
    return render_template('index.html') 
@app.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        username=request.form['uname']
        password=request.form['password']
        useremail=request.form['email']
        print(request.form)
        gotp=genotp()
        users={'username':username, 'password':password, 'useremail': useremail,'gotp':gotp}
        print(gotp)
        subject="OTP for SNM Registration"
        body=f'OTP for SNM APP REGISTRAION  "{gotp}"'
        sendmail(to=useremail, subject=subject,body=body)
        flash("OTP Was Sent to your Email Successfully!!")
        return redirect(url_for('otp',pendata=endata(data=users)))
    return render_template('register.html')

@app.route('/otp/<pendata>',methods=['GET','POST'])
def otp(pendata):
    if request.method=='POST':
        uotp=request.form['otp']
        try:
            ddata=dndata(data=pendata)
        except Exception as e:
            print(e)
            flash('Couldnot Lod Page')
            return redirect(url_for('register'))
        else:
            if uotp==ddata['gotp']:
                cursor=mydb.cursor()
                cursor.execute('insert into users values(%s,%s,%s)',[ddata["useremail"],ddata["username"],ddata["password"]])
                mydb.commit()
                cursor.close()
                flash('you are successfully registered in')
                return redirect(url_for('login'))
            else:
                flash(" Warning!!! Entered OTP is Incorrect.")
                return redirect(url_for('index'))
        finally:
            print('codeexecuted')
    return render_template('otp.html',)

@app.route('/login', methods=['GET','POST'])
def login():
    if not session.get('useremail'):
        if request.method=='POST':
            uemail=request.form['email']
            upassword=request.form['password']
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select count(user_email) from users where user_email =%s',[uemail])
                count_email=cursor.fetchone()
            except Exception as e:
                print(f'error in fetching user data :{e}')
                flash(f"Couldn't fetch the page")
                return redirect (url_for('login'))
            else:
                if count_email[0]==1:
                    cursor.execute('select password from users where user_email =%s',[uemail])
                    stored_psd=cursor.fetchone()
                    print(stored_psd[0])
                    print(upassword.encode('utf-8'))
                    if stored_psd[0]==upassword.encode('utf-8'):
                        session['useremail']=uemail
                        print(session)
                        flash('You are in dashboard!')
                        return redirect(url_for('dashboard'))
                    else:
                        flash('Password wrong please Check')
                        return redirect(url_for('login'))
                else:
                    flash('You entered the invalid email. You need to register.')
    else:
        return redirect(url_for('dashboard'))

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if session.get('useremail'):
        return render_template('dashboard.html')
    else:
        flash('pls login')
        return redirect(url_for('login'))
@app.route('/logout')
def logout():
    if session.get('useremail'):
        session.pop('useremail')
        print(session)
        flash('you are logged out')
        return redirect(url_for('login'))
    else:
        flash('you are not logged out')
        return redirect(url_for('login'))
@app.route('/addnotes',methods=['GET','POST'])
def addnotes():
    if session.get('useremail'):
        if request.method=='POST':
            title=request.form['title']
            description=request.form['description']
            cursor=mydb.cursor(buffered=True)
            cursor.execute('insert into notes(title,description,user_email) values(%s,%s,%s)',[title,description,session.get('useremail')])
            mydb.commit()
            cursor.close()
            flash('Notes added successfully')
            return redirect(url_for('dashboard'))
        return render_template('addnotes.html')
    else:
        return redirect(url_for('login'))
@app.route('/viewall',methods=['GET','POST'])
def viewall():
    if session.get('useremail'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select n_id,title,create_at from notes where user_email=%s',[session.get('useremail')])
            allnotesdata=cursor.fetchall()
            print(allnotesdata)
            cursor.close()
        except Exception as e:
            print(f"Error in finding data {e}")
            flash(f"could not refresh the page")
            return redirect(url_for('dashboard'))
        else:
            return render_template('viewall.html',data=allnotesdata)
    else:
        return redirect(url_for('login'))
@app.route('/viewnotes/<int:nid>')
def viewnotes(nid):
    if session.get('useremail'):
        cursor = mydb.cursor(buffered=True)
        cursor.execute('select * from notes where n_id=%s and user_email=%s',[nid,session.get('useremail')])
        notedata=cursor.fetchone()
        cursor.close()
        return render_template('viewnotes.html',notedata=notedata)
    else:
        return redirect(url_for('login'))
@app.route('/updatenotes/<nid>',methods=['GET','POST'])
def updatenotes(nid):
    if session.get('useremail'):
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select * from notes where n_id=%s and user_email=%s',[nid,session.get('useremail')])
        stored_ndata=cursor.fetchone()#(1,'python','simple and easy','202)
        cursor.close()
        print(stored_ndata)
        if request.method=='POST':
            title=request.form['title']
            description=request.form['description']
            cursor=mydb.cursor(buffered=True)
            cursor.execute('update notes set title=%s,description=%s where n_id=%s and user_email=%s',[title,description,nid,session.get('useremail')])
            mydb.commit()
            cursor.close()
            flash(f'Notes with id {nid} updated successfully')
            return redirect(url_for('viewnotes',nid=nid))
        return render_template('updatenotes.html',stored_ndata=stored_ndata)
    else:
        return redirect(url_for('login'))

@app.route('/deletenotes/<nid>')
def deletenotes(nid):
    if session.get('useremail'):
        cursor=mydb.cursor(buffered=True)
        cursor.execute('delete from notes where n_id=%s and user_email=%s',[nid,session.get('useremail')])
        mydb.commit()
        cursor.close()
        flash(f'Notes {nid} delete successfully')
        return redirect(url_for('viewall'))
    else:
        flash('pls login first')
        return redirect(url_for('login'))

@app.route('/fileupload',methods=['GET','POST'])
def fileupload():
    if session.get('useremail'):
        if request.method=='POST':
            file_data=request.files['file']#<fileStor
            #print(file_data.filename)
            fname=file_data.filename
            fdata=file_data.read()
            print(fdata)
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('insert into filedata(file_name,f_data,useremail) values(%s,%s,%s)',[fname,fdata,session.get('useremail')])
                mydb.commit()
                cursor.close()
            except Exception as e:
                print(e)
                flash('could not upload file')
                return redirect(url_for('fileupload'))
            else:
                flash('file has been uloaded successfully')
                return redirect(url_for('fileupload'))
        return render_template('fileupload.html') 
    else:
        flash('pls login first')
        return redirect(url_for('login'))
@app.route('/viewfiles')
def viewfiles():
    if session.get('useremail'):
        try:
            cursor=mydb.cursor(buffered=True) #
            cursor.execute('select f_id,file_name,created_at from filedata where useremail=%s',[session.get('useremail')])
            allfiledata=cursor.fetchall()
        except Exception as e:
            print(e)
            flash('could not fresh the page')
            return redirect(url_for('dashboard'))
        else:

         return render_template('files.html',data=allfiledata)
    else:
        flash('pls login first')
        return redirect(url_for('login'))
@app.route('/fileview/<fid>')
def fileview(fid):
    if session.get('useremail'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select file_name,f_data from filedata where f_id=%s and useremail=%s',[fid,session.get('useremail')])
            filename,filedata=cursor.fetchone()#('key.py','45346fghjjkj457')
            bytes_data=BytesIO(filedata)
            return send_file(bytes_data,download_name=filename,as_attachment=False)
        except Exception as e:
            print(e)
            flash('could not fetch the file')
            return redirect(url_for('viewfiles'))
    else:
        flash('pls login first')
        return redirect(url_for('login'))
@app.route('/fildownload/<fid>')
def filedownload(fid):
    if session.get('useremail'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select file_name,f_data from filedata where f_id=%s and useremail=%s',[fid,session.get('useremail')])
            filename,filedata=cursor.fetchone()#('key.py','45346fghjjkj457')
            bytes_data=BytesIO(filedata)
            return send_file(bytes_data,download_name=filename,as_attachment=True)
        except Exception as e:
            print(e)
            flash('could not fetch the file')
            return redirect(url_for('viewfiles'))
    else:
        flash('pls login first')
        return redirect(url_for('login'))
@app.route('/filedelete/<fid>')
def filedelete(fid):
    if session.get('useremail'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('delete from filedata where f_id=%s and useremail=%s',[fid,session.get('useremail')])
            mydb.commit()
        except Exception as e:
            prit(e)
            flash('could not delete file')
            return redirect(url_for('dashboard'))
        else:
                flash(f'file delete successfuly')
                return redirect(url_for('viewfiles'))
    else:
        flash('pls login first')
        return redirect(url_for('login'))
@app.route('/search',methods=['GET','POST'])
def search():
    if session.get('useremail'):
        if request.method=='POST':
            s_data=request.form['sdata']
            strg=['A-Za_z0-9']
            pattern=re.compile(f'^{strg}',re.IGNORECASE)
            if (pattern.match(s_data)):
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select * from notes where title like %s and user_email=%s',[s_data+'%',session.get('useremail')])
               
                matched_data=cursor.fetchall()
                return render_template('dashboard.html',matched_data=matched_data)
            else:
                flash('no Result found')
                return render_template('dashboard')
    else:
        flash('pls login first')
        return redirect(url_for('login'))
@app.route('/getexceldata')
def getexceldata():
    if session.get('useremail'):
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select n_id,title,create_at,description from notes where user_email=%s',[session.get('useremail')])
        notesdata=cursor.fetchall()#[(1,'python','2025-03-10'),(3,'oops','2025-03-10 12:05:49')]
        columns=['Notesid','Title','Create_at','Content']
        array_data=[list(i) for i in notesdata] 
        array_data.insert(0,columns) #[['Notesid','Title','Created_at',],[1,'python','2025-03-10 12:05:49'],[3,'oops','2025-03-49'] ]
        return excel.make_response_from_array(array_data,'xlsx',filename=notesdata)
    else:
        flash('pls login first')
        return redirect(url_for('login'))
@app.route('/forgotpassword',methods=['GET','POST'])
def forgotpassword():
    if request.method=='POST':
        user_email=request.form['email']
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(user_email) from users where user_email=%s',[user_email])
            email_count=cursor.fetchone()
        except Exception as e:
            print(e)
            flash('couldnot load page')
            return redirect(url_for('index'))
        else:
            if email_count[0]==1:
                subject='Reset lonk for SNM Application'
                body=f"Password Reset link for the SNM app pls click on it: {url_for('changepassword',data=endata(data=user_email),_external=True)}"
                sendmail(to=user_email,subject=subject,body=body)
                flash('Reset link has been sent to given email')
                return redirect(url_for('forgotpassword'))
            else:
                flash('pls register first')
                return redirect(url_for('index'))
    return render_template('forgot.html')

@app.route('/changepassword/<data>',methods=['GET','POST'])
def changepassword(data):
    return 'Hello'
app.run(debug=True,use_reloader=True)    #pip install pyexcel-xlsx==0.6.0











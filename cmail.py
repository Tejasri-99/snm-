import smtplib
from email.message import EmailMessage
def sendmail(to,subject,body):
    server=smtplib.SMTP_SSL('smtp.gmail.com',465)
    server.login('tejapamulapati99@gmail.com','cxpd wkmf fpbf jsgw')
    msg=EmailMessage()
    msg['FROM']='tejapamulapati99@gmail.com'
    msg['SUBJECT']=subject
    msg['TO']=to
    msg.set_content(body)
    server.send_message(msg)
    server.close()
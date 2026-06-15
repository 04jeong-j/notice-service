from app import create_app
from app.schedulers import schedule_crawler

app = create_app()

schedule_crawler(app)

if __name__ == '__main__':
    print("Application started")
    app.run(debug=True, host='0.0.0.0', port=5000)

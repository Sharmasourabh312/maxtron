# Install requirements
pip install -r requirements.txt

# Run command to Create migrations file
python manage.py makemigrations

# Run Command to migrate
python manage.py migrate

# Run Django Server
python manage.py runsever

# To create Plans run command
python manage.py insert_plans

# Import postman_collection.json file in Postman

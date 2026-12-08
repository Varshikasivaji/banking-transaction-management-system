from banking import create_app

app = create_app()

if __name__ == "__main__":
    # Local development only. Do not expose this development server publicly.
    app.run(debug=True)

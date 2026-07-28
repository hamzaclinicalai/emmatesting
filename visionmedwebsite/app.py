from flask import Flask, render_template, request
from datetime import datetime

def create_app() -> Flask:
    """Create and configure the Flask application.

    Returns
    -------
    Flask
        The configured Flask app.
    """
    app = Flask(__name__)

    @app.route("/")
    def index() -> str:
        """
        Render the home page.

        Returns
        -------
        str
            Rendered HTML of the home page.
        """
        # Pass the current year to the template for copyright
        current_year = datetime.utcnow().year
        return render_template("index.html", year=current_year)

    @app.route("/emma")
    def emma() -> str:
        """
        Render the EMMA timeline page.

        Returns
        -------
        str
            Rendered HTML of the EMMA page.
        """
        current_year = datetime.utcnow().year
        return render_template("emma.html", year=current_year)

    @app.route("/platform")
    def platform() -> str:
        """
        Render the Platform Overview page.

        Returns
        -------
        str
            Rendered HTML of the platform page.
        """
        current_year = datetime.utcnow().year
        return render_template("platform.html", year=current_year)

    @app.route("/safety")
    def safety() -> str:
        """
        Render the Safety, Validation & Governance page.

        Returns
        -------
        str
            Rendered HTML of the safety page.
        """
        current_year = datetime.utcnow().year
        return render_template("safety.html", year=current_year)

    @app.route("/fields-of-use")
    def fields_of_use() -> str:
        """
        Render the EMMA Fields of Use page.

        Returns
        -------
        str
            Rendered HTML of the fields-of-use page.
        """
        current_year = datetime.utcnow().year
        return render_template("fields_of_use.html", year=current_year)

    @app.route("/oem")
    def oem() -> str:
        """
        Render the Why OEMs Partner With VisionMed page.

        Returns
        -------
        str
            Rendered HTML of the OEM page.
        """
        current_year = datetime.utcnow().year
        return render_template("oem.html", year=current_year)

    @app.route("/news")
    def news() -> str:
        """
        Render the News & Updates page.

        Returns
        -------
        str
            Rendered HTML of the news page.
        """
        current_year = datetime.utcnow().year
        return render_template("news.html", year=current_year)

    @app.route("/team")
    def team() -> str:
        """
        Render the Leadership & Advisors page.

        Returns
        -------
        str
            Rendered HTML of the team page.
        """
        current_year = datetime.utcnow().year
        return render_template("team.html", year=current_year)

    @app.route("/videos", methods=["GET", "POST"])
    def videos() -> str:
        """
        Render the hidden Videos page. A key must be provided via form submission
        to unlock access. Without the correct key, the page prompts for a
        password. Incorrect entries display an error message.

        Returns
        -------
        str
            Rendered HTML of the videos page (authorized or unauthorized).
        """
        current_year = datetime.utcnow().year
        authorized = False
        error = False
        if request.method == "POST":
            # Retrieve secret from posted form data
            key = request.form.get("key", "")
            if key == "visionmedemma":
                authorized = True
            else:
                error = True
        # unauthorized is the inverse of authorized; used in template logic
        return render_template(
            "videos.html",
            year=current_year,
            unauthorized=not authorized,
            error=error,
        )

    return app

# Expose a WSGI application for production servers (e.g., Gunicorn on Heroku)
# Gunicorn looks for this attribute when using the Procfile entry: `gunicorn app:application`.
application = create_app()

# When running locally with `python app.py`, create and run the app
if __name__ == "__main__":
    # Use a port from the environment or default to 5000 for local development
    import os
    port = int(os.environ.get("PORT", 5000))
    # threaded=True so large static assets (hero video) don't block other requests
    application.run(host="0.0.0.0", port=port, debug=True, threaded=True)
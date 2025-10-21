"""
Flask web application for AI RTMP Translation
"""
from flask import Flask, render_template, request, jsonify, Response
from flask_cors import CORS
from src.pipeline import TranslationPipeline
from src.config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Initialize pipeline
pipeline = TranslationPipeline()
config = Config()


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/api/initialize', methods=['POST'])
def initialize():
    """Initialize the translation pipeline"""
    try:
        pipeline.initialize()
        return jsonify({'success': True, 'message': 'Pipeline initialized'})
    except Exception as e:
        logger.error(f"Error initializing pipeline: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/start', methods=['POST'])
def start_pipeline():
    """Start the translation pipeline"""
    try:
        data = request.json or {}

        # Set configuration if provided
        if 'target_language' in data:
            pipeline.set_target_language(data['target_language'])

        if 'voice_gender' in data:
            pipeline.set_voice_gender(data['voice_gender'])

        if 'source_language' in data:
            pipeline.set_source_language(data['source_language'])

        pipeline.start()

        return jsonify({
            'success': True,
            'message': 'Pipeline started',
            'status': pipeline.get_status()
        })

    except Exception as e:
        logger.error(f"Error starting pipeline: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/stop', methods=['POST'])
def stop_pipeline():
    """Stop the translation pipeline"""
    try:
        pipeline.stop()
        return jsonify({'success': True, 'message': 'Pipeline stopped'})
    except Exception as e:
        logger.error(f"Error stopping pipeline: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get pipeline status"""
    try:
        status = pipeline.get_status()
        return jsonify({'success': True, 'status': status})
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/settings', methods=['POST'])
def update_settings():
    """Update pipeline settings"""
    try:
        data = request.json

        if 'target_language' in data:
            pipeline.set_target_language(data['target_language'])

        if 'voice_gender' in data:
            pipeline.set_voice_gender(data['voice_gender'])

        if 'source_language' in data:
            pipeline.set_source_language(data['source_language'])

        return jsonify({
            'success': True,
            'message': 'Settings updated',
            'status': pipeline.get_status()
        })

    except Exception as e:
        logger.error(f"Error updating settings: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/languages', methods=['GET'])
def get_languages():
    """Get supported languages"""
    return jsonify({
        'success': True,
        'languages': config.SUPPORTED_LANGUAGES
    })


@app.route('/api/replacements', methods=['GET'])
def get_replacements():
    """Get all word replacements"""
    try:
        if not pipeline.word_replacement_service:
            return jsonify({'success': False, 'error': 'Pipeline not initialized'}), 400

        replacements = pipeline.word_replacement_service.get_all_replacements()
        return jsonify({
            'success': True,
            'replacements': replacements
        })
    except Exception as e:
        logger.error(f"Error getting replacements: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/replacements', methods=['POST'])
def add_replacement():
    """Add a word replacement"""
    try:
        if not pipeline.word_replacement_service:
            return jsonify({'success': False, 'error': 'Pipeline not initialized'}), 400

        data = request.json
        original = data.get('original', '').strip()
        replacement = data.get('replacement', '').strip()
        case_sensitive = data.get('case_sensitive', False)

        if not original:
            return jsonify({'success': False, 'error': 'Original word/phrase is required'}), 400

        if not replacement:
            return jsonify({'success': False, 'error': 'Replacement word/phrase is required'}), 400

        success = pipeline.word_replacement_service.add_replacement(
            original, replacement, case_sensitive
        )

        if success:
            return jsonify({
                'success': True,
                'message': 'Replacement added',
                'replacements': pipeline.word_replacement_service.get_all_replacements()
            })
        else:
            return jsonify({'success': False, 'error': 'Failed to add replacement'}), 400

    except Exception as e:
        logger.error(f"Error adding replacement: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/replacements/<original>', methods=['DELETE'])
def delete_replacement(original):
    """Delete a word replacement"""
    try:
        if not pipeline.word_replacement_service:
            return jsonify({'success': False, 'error': 'Pipeline not initialized'}), 400

        success = pipeline.word_replacement_service.remove_replacement(original)

        if success:
            return jsonify({
                'success': True,
                'message': 'Replacement deleted',
                'replacements': pipeline.word_replacement_service.get_all_replacements()
            })
        else:
            return jsonify({'success': False, 'error': 'Replacement not found'}), 404

    except Exception as e:
        logger.error(f"Error deleting replacement: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/replacements/clear', methods=['POST'])
def clear_replacements():
    """Clear all word replacements"""
    try:
        if not pipeline.word_replacement_service:
            return jsonify({'success': False, 'error': 'Pipeline not initialized'}), 400

        pipeline.word_replacement_service.clear_all_replacements()

        return jsonify({
            'success': True,
            'message': 'All replacements cleared'
        })

    except Exception as e:
        logger.error(f"Error clearing replacements: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/replacements/import', methods=['POST'])
def import_replacements():
    """Import multiple replacements"""
    try:
        if not pipeline.word_replacement_service:
            return jsonify({'success': False, 'error': 'Pipeline not initialized'}), 400

        data = request.json
        replacements_list = data.get('replacements', [])

        if not replacements_list:
            return jsonify({'success': False, 'error': 'No replacements provided'}), 400

        pipeline.word_replacement_service.import_replacements(replacements_list)

        return jsonify({
            'success': True,
            'message': f'Imported {len(replacements_list)} replacements',
            'replacements': pipeline.word_replacement_service.get_all_replacements()
        })

    except Exception as e:
        logger.error(f"Error importing replacements: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/replacements/export/csv', methods=['GET'])
def export_replacements_csv():
    """Export replacements as CSV file"""
    try:
        if not pipeline.word_replacement_service:
            return jsonify({'success': False, 'error': 'Pipeline not initialized'}), 400

        csv_content = pipeline.word_replacement_service.export_to_csv()

        return Response(
            csv_content,
            mimetype='text/csv',
            headers={
                'Content-Disposition': 'attachment; filename=word_replacements.csv'
            }
        )

    except Exception as e:
        logger.error(f"Error exporting CSV: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/replacements/import/csv', methods=['POST'])
def import_replacements_csv():
    """Import replacements from CSV file"""
    try:
        if not pipeline.word_replacement_service:
            return jsonify({'success': False, 'error': 'Pipeline not initialized'}), 400

        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400

        if not file.filename.endswith('.csv'):
            return jsonify({'success': False, 'error': 'File must be a CSV'}), 400

        # Read CSV content
        csv_content = file.read().decode('utf-8')

        # Import replacements
        count = pipeline.word_replacement_service.import_from_csv(csv_content)

        return jsonify({
            'success': True,
            'message': f'Imported {count} replacements from CSV',
            'replacements': pipeline.word_replacement_service.get_all_replacements()
        })

    except Exception as e:
        logger.error(f"Error importing CSV: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    app.run(
        host=config.FLASK_HOST,
        port=config.FLASK_PORT,
        debug=config.FLASK_DEBUG
    )

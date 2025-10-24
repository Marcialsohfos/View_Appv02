from flask import Flask, render_template, request, send_file, flash, jsonify
from flask_cors import CORS
import os
from datetime import datetime
import logging
import json

from ai_enhance import AIEnhance
from presentation_generator import PresentationGenerator
from model_loader import get_summarizer

# Configuration logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = '007109'
CORS(app)  # Important pour permettre les requêtes du frontend

# Initialisation des services
ai_service = AIEnhance()
presentation_generator = PresentationGenerator()

def create_presentation_structure(texte):
    """Crée la structure de présentation avec analyse IA"""
    analysis = ai_service.analyze_text_advanced(texte)
    summary = ai_service.smart_summarize(texte)
    structure = {
        "title": f"Présentation: {analysis['content_analysis'].capitalize()}",
        "slides": analysis["recommended_structure"]["slides"],
        "key_points": analysis["keywords"][:8],
        "style_recommendation": analysis["recommended_structure"]["recommended_style"],
        "analysis_metadata": analysis
    }
    return structure, summary
def extract_texte_from_request(req):
    texte = ""
    if req.data:
        raw = req.get_data(as_text=True)
        try:
            data = json.loads(raw)
            texte = data.get('texte', '')
        except:
            texte = raw
    elif req.is_json:
        data = req.get_json(silent=True) or {}
        texte = data.get('texte', '')
    return texte.strip()


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate_presentation', methods=['POST'])
def generate():
    try:
        texte = request.form.get('texte', '').strip()
        style = request.form.get('style', 'professionnel')

        if not texte:
            flash('Veuillez entrer du texte pour générer la présentation.', 'error')
            return render_template('index.html')

        if len(texte) < 50:
            flash('Le texte est trop court. Veuillez fournir au moins 50 caractères.', 'warning')
            return render_template('index.html')

        logger.info(f"🚀 Génération IA pour {len(texte)} caractères")
        structure, summary = create_presentation_structure(texte)
        filename = presentation_generator.generate_presentation(structure, style)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        download_filename = f"presentation_ia_{timestamp}.pptx"

        flash('🎉 Présentation générée avec succès!', 'success')
        return send_file(filename, as_attachment=True, download_name=download_filename)

    except Exception as e:
        logger.error(f"❌ Erreur lors de la génération: {e}")
        flash(f'Erreur: {str(e)}', 'error')
        return render_template('index.html')

# SOLUTION DÉFINITIVE - ENDPOINTS CORRIGÉS
@app.route('/api/analyze', methods=['POST', 'OPTIONS'])
def api_analyze():
    try:
        # Gérer les requêtes OPTIONS pour CORS
        if request.method == 'OPTIONS':
            return '', 200
            
        # DEBUG: Afficher tout
        logger.info("🔍 NOUVELLE REQUÊTE ANALYSE")
        logger.info(f"Content-Type: {request.content_type}")
        logger.info(f"Data length: {len(request.data) if request.data else 0}")
        
        texte = ""
        
        # Méthode PRINCIPALE - Traiter les données brutes directement
        if request.data:
            raw_data = request.get_data(as_text=True)
            logger.info(f"📥 Données brutes reçues: {raw_data[:200]}...")
            
            if raw_data.strip():
                try:
                    # Essayer de parser comme JSON
                    data = json.loads(raw_data)
                    texte = data.get('texte', '')
                    logger.info(f"✅ JSON parsé - Texte: {len(texte)} caractères")
                except json.JSONDecodeError:
                    # Si échec JSON, prendre comme texte direct
                    texte = raw_data
                    logger.info(f"✅ Texte brut - Texte: {len(texte)} caractères")
        
        # Méthode alternative
        if not texte and request.is_json:
            data = request.get_json(silent=True) or {}
            texte = data.get('texte', '')
            logger.info(f"✅ request.get_json - Texte: {len(texte)} caractères")
        
        # Nettoyer
        texte = texte.strip() if texte else ""
        
        logger.info(f"📄 Texte final: {len(texte)} caractères")
        
        if not texte:
            logger.error("❌ TEXTE MANQUANT")
            return jsonify({
                'success': False, 
                'error': 'Texte manquant',
                'debug': {
                    'content_type': request.content_type,
                    'data_received': raw_data[:500] if 'raw_data' in locals() else None,
                    'data_length': len(request.data) if request.data else 0
                }
            }), 400

        if len(texte) < 10:
            return jsonify({
                'success': False, 
                'error': 'Texte trop court. Minimum 10 caractères.'
            }), 400

        # Effectuer l'analyse
        logger.info(f"🔍 Début analyse IA...")
        structure, summary = create_presentation_structure(texte)
        
        return jsonify({
            'success': True,
            'structure': structure,
            'summary': summary,
            'analysis': structure['analysis_metadata']
        })
        
    except Exception as e:
        logger.error(f"❌ Erreur analyse: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/summarize', methods=['POST', 'OPTIONS'])
def api_summarize():
    try:
        if request.method == 'OPTIONS':
            return '', 200
            
        texte = ""
        
        # Même logique que analyse
        if request.data:
            raw_data = request.get_data(as_text=True)
            if raw_data.strip():
                try:
                    data = json.loads(raw_data)
                    texte = data.get('texte', '')
                except json.JSONDecodeError:
                    texte = raw_data
        
        if not texte and request.is_json:
            data = request.get_json(silent=True) or {}
            texte = data.get('texte', '')
        
        texte = texte.strip() if texte else ""
        
        if not texte:
            return jsonify({'success': False, 'error': 'Texte manquant'}), 400

        summary = ai_service.smart_summarize(texte)
        
        return jsonify({
            'success': True, 
            'summary': summary
        })
        
    except Exception as e:
        logger.error(f"❌ Erreur résumé: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/generate-presentation', methods=['POST', 'OPTIONS'])
def api_generate_presentation():
    try:
        if request.method == 'OPTIONS':
            return '', 200
            
        texte = ""
        
        # Même logique
        if request.data:
            raw_data = request.get_data(as_text=True)
            if raw_data.strip():
                try:
                    data = json.loads(raw_data)
                    texte = data.get('texte', '')
                except json.JSONDecodeError:
                    texte = raw_data
        
        if not texte and request.is_json:
            data = request.get_json(silent=True) or {}
            texte = data.get('texte', '')
        
        texte = texte.strip() if texte else ""
        
        if not texte:
            return jsonify({'success': False, 'error': 'Texte manquant'}), 400

        if len(texte) < 50:
            return jsonify({'success': False, 'error': 'Le texte est trop court. Minimum 50 caractères.'}), 400

        logger.info(f"🚀 Génération présentation: {len(texte)} caractères")
        structure, summary = create_presentation_structure(texte)
        filename = presentation_generator.generate_presentation(structure, 'professionnel')

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        download_filename = f"presentation_ia_{timestamp}.pptx"

        return send_file(filename, as_attachment=True, download_name=download_filename)

    except Exception as e:
        logger.error(f"❌ Erreur génération: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/extract-text', methods=['POST'])
def api_extract_text():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'Aucun fichier fourni'}), 400
            
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'Aucun fichier sélectionné'}), 400

        # Simulation d'extraction
        filename = file.filename.lower()
        
        if filename.endswith('.txt'):
            text_content = file.read().decode('utf-8')
        else:
            text_content = f"Contenu simulé du fichier {filename}."
            
            try:
                file_content = file.read().decode('utf-8', errors='ignore')
                if file_content.strip():
                    text_content = file_content
            except:
                pass

        return jsonify({
            'success': True, 
            'text': text_content,
            'filename': filename
        })
        
    except Exception as e:
        logger.error(f"❌ Erreur extraction: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# Route de test
@app.route('/api/test', methods=['POST'])
def test_endpoint():
    """Test simple"""
    data = request.get_json() or {}
    return jsonify({
        'success': True,
        'message': 'Test réussi!',
        'received': data.get('texte', 'Rien reçu')
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'service': 'Presentation Generator'})
@app.route('/api/debug-fix', methods=['POST'])
def debug_fix():
    """Solution ultime - prend le texte directement du body"""
    raw_text = request.get_data(as_text=True)
    logger.info(f"📥 Texte brut reçu: {len(raw_text)} caractères")
    
    if not raw_text.strip():
        return jsonify({'success': False, 'error': 'Texte vide'}), 400
    
    # Traiter directement le texte
    structure, summary = create_presentation_structure(raw_text)
    
    return jsonify({
        'success': True,
        'message': 'Solution ultime fonctionne!',
        'summary': summary,
        'text_length': len(raw_text)
    })

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("DEBUG", "True").lower() == "true"
    logger.info(f"🚀 Serveur Flask démarré sur le port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)
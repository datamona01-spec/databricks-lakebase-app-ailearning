"""Research Learning Assistant - Flask web application."""
import os
import json
from flask import Flask, render_template, request, jsonify, redirect, url_for
from database import (
    init_db, get_session, LearningObjective, Paper, Collection, StudyPlan
)
from openalex_client import OpenAlexClient

app = Flask(__name__)

# Initialize database on startup
try:
    init_db()
    print("Database initialized successfully")
except Exception as e:
    print(f"Error initializing database: {e}")

# Initialize OpenAlex client
openalex = OpenAlexClient()


@app.route('/')
def index():
    """Home page with overview."""
    session = get_session()
    try:
        objectives_count = session.query(LearningObjective).count()
        papers_count = session.query(Paper).count()
        collections_count = session.query(Collection).count()
        
        recent_objectives = session.query(LearningObjective).order_by(
            LearningObjective.created_at.desc()
        ).limit(5).all()
        
        return render_template('index.html',
                             objectives_count=objectives_count,
                             papers_count=papers_count,
                             collections_count=collections_count,
                             recent_objectives=recent_objectives)
    finally:
        session.close()


@app.route('/objectives')
def objectives_list():
    """List all learning objectives."""
    session = get_session()
    try:
        objectives = session.query(LearningObjective).order_by(
            LearningObjective.created_at.desc()
        ).all()
        return render_template('objectives.html', objectives=objectives)
    finally:
        session.close()


@app.route('/objectives/create', methods=['POST'])
def create_objective():
    """Create a new learning objective."""
    data = request.get_json()
    title = data.get('title')
    description = data.get('description', '')
    
    if not title:
        return jsonify({'error': 'Title is required'}), 400
    
    session = get_session()
    try:
        objective = LearningObjective(title=title, description=description)
        session.add(objective)
        session.commit()
        return jsonify({
            'id': objective.id,
            'title': objective.title,
            'description': objective.description,
            'created_at': objective.created_at.isoformat()
        })
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


@app.route('/objectives/<int:obj_id>/delete', methods=['POST'])
def delete_objective(obj_id):
    """Delete a learning objective."""
    session = get_session()
    try:
        objective = session.query(LearningObjective).get(obj_id)
        if not objective:
            return jsonify({'error': 'Objective not found'}), 404
        
        session.delete(objective)
        session.commit()
        return jsonify({'success': True})
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


@app.route('/papers')
def papers_list():
    """List all saved papers."""
    session = get_session()
    try:
        papers = session.query(Paper).order_by(
            Paper.created_at.desc()
        ).all()
        return render_template('papers.html', papers=papers)
    finally:
        session.close()


@app.route('/papers/search', methods=['POST'])
def search_papers():
    """Search for papers using OpenAlex."""
    data = request.get_json()
    query = data.get('query')
    limit = data.get('limit', 20)
    
    if not query:
        return jsonify({'error': 'Query is required'}), 400
    
    try:
        works = openalex.search_works(query, limit=limit)
        results = [openalex.format_work(work) for work in works]
        return jsonify({'results': results})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/papers/save', methods=['POST'])
def save_paper():
    """Save a paper to the database."""
    data = request.get_json()
    
    session = get_session()
    try:
        # Check if paper already exists
        existing = session.query(Paper).filter_by(
            openalex_id=data['openalex_id']
        ).first()
        
        if existing:
            return jsonify({
                'id': existing.id,
                'message': 'Paper already saved'
            })
        
        # Create new paper
        paper = Paper(
            openalex_id=data['openalex_id'],
            title=data['title'],
            authors=data.get('authors', ''),
            abstract=data.get('abstract', ''),
            publication_year=data.get('publication_year'),
            doi=data.get('doi'),
            url=data.get('url'),
            cited_by_count=data.get('cited_by_count', 0),
            topics=data.get('topics', '')
        )
        session.add(paper)
        session.commit()
        
        return jsonify({
            'id': paper.id,
            'message': 'Paper saved successfully'
        })
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


@app.route('/papers/<int:paper_id>/delete', methods=['POST'])
def delete_paper(paper_id):
    """Delete a saved paper."""
    session = get_session()
    try:
        paper = session.query(Paper).get(paper_id)
        if not paper:
            return jsonify({'error': 'Paper not found'}), 404
        
        session.delete(paper)
        session.commit()
        return jsonify({'success': True})
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


@app.route('/collections')
def collections_list():
    """List all paper collections."""
    session = get_session()
    try:
        collections = session.query(Collection).order_by(
            Collection.created_at.desc()
        ).all()
        return render_template('collections.html', collections=collections)
    finally:
        session.close()


@app.route('/collections/create', methods=['POST'])
def create_collection():
    """Create a new collection."""
    data = request.get_json()
    name = data.get('name')
    description = data.get('description', '')
    
    if not name:
        return jsonify({'error': 'Name is required'}), 400
    
    session = get_session()
    try:
        collection = Collection(name=name, description=description)
        session.add(collection)
        session.commit()
        return jsonify({
            'id': collection.id,
            'name': collection.name,
            'description': collection.description
        })
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


@app.route('/collections/<int:coll_id>/add_paper', methods=['POST'])
def add_paper_to_collection(coll_id):
    """Add a paper to a collection."""
    data = request.get_json()
    paper_id = data.get('paper_id')
    
    if not paper_id:
        return jsonify({'error': 'Paper ID is required'}), 400
    
    session = get_session()
    try:
        collection = session.query(Collection).get(coll_id)
        paper = session.query(Paper).get(paper_id)
        
        if not collection:
            return jsonify({'error': 'Collection not found'}), 404
        if not paper:
            return jsonify({'error': 'Paper not found'}), 404
        
        if paper not in collection.papers:
            collection.papers.append(paper)
            session.commit()
            return jsonify({'success': True, 'message': 'Paper added'})
        else:
            return jsonify({'success': True, 'message': 'Paper already in collection'})
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


@app.route('/collections/<int:coll_id>/delete', methods=['POST'])
def delete_collection(coll_id):
    """Delete a collection."""
    session = get_session()
    try:
        collection = session.query(Collection).get(coll_id)
        if not collection:
            return jsonify({'error': 'Collection not found'}), 404
        
        session.delete(collection)
        session.commit()
        return jsonify({'success': True})
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


@app.route('/study-plans')
def study_plans_list():
    """List all study plans."""
    session = get_session()
    try:
        plans = session.query(StudyPlan).order_by(
            StudyPlan.created_at.desc()
        ).all()
        return render_template('study_plan.html', plans=plans)
    finally:
        session.close()


@app.route('/study-plans/generate', methods=['POST'])
def generate_study_plan():
    """Generate a study plan for an objective.
    
    This is a placeholder - integrate with Agent Bricks for real AI generation.
    """
    data = request.get_json()
    objective_id = data.get('objective_id')
    collection_ids = data.get('collection_ids', [])
    
    if not objective_id:
        return jsonify({'error': 'Objective ID is required'}), 400
    
    session = get_session()
    try:
        objective = session.query(LearningObjective).get(objective_id)
        if not objective:
            return jsonify({'error': 'Objective not found'}), 404
        
        # Get papers from collections
        papers = []
        for coll_id in collection_ids:
            collection = session.query(Collection).get(coll_id)
            if collection:
                papers.extend(collection.papers)
        
        # Generate plan content (placeholder - replace with Agent Bricks call)
        plan_content = f"""# Study Plan: {objective.title}

## Objective
{objective.description}

## Resources ({len(papers)} papers)
"""
        for i, paper in enumerate(papers, 1):
            plan_content += f"\n{i}. **{paper.title}** ({paper.publication_year})\n"
            plan_content += f"   - Authors: {paper.authors}\n"
            if paper.url:
                plan_content += f"   - URL: {paper.url}\n"
        
        plan_content += """\n## Suggested Learning Path

1. Start with foundational papers (earliest publications)
2. Progress to recent developments
3. Focus on highly-cited works for key concepts
4. Review abstracts first, then dive deep into relevant sections

## Next Steps

- Create summaries for each paper
- Identify key concepts and connections
- Practice implementing ideas
- Discuss findings with peers or mentors
"""
        
        # Save study plan
        plan = StudyPlan(
            objective_id=objective_id,
            plan_content=plan_content
        )
        session.add(plan)
        session.commit()
        
        return jsonify({
            'id': plan.id,
            'plan_content': plan.plan_content,
            'created_at': plan.created_at.isoformat()
        })
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


if __name__ == '__main__':
    port = int(os.getenv('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=True)
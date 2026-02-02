from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import os
import json

# Create Flask app
app = Flask(__name__)

# Configure CORS to allow your frontend domain
# In production, replace '*' with your actual frontend URL
CORS(app, resources={
    r"/api/*": {
        "origins": "*",  # Change this to your frontend URL in production
        "methods": ["GET", "POST", "PUT", "DELETE", "PATCH"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Sample data storage (in-memory)
# Note: In production, you should use a real database like PostgreSQL
users = [
    {"id": 1, "name": "Alice", "email": "alice@example.com", "created_at": "2024-01-01T10:00:00"},
    {"id": 2, "name": "Bob", "email": "bob@example.com", "created_at": "2024-01-02T11:00:00"}
]

tasks = [
    {"id": 1, "title": "Learn APIs", "completed": False, "priority": "high", "created_at": "2024-01-01T10:00:00"},
    {"id": 2, "title": "Build a project", "completed": False, "priority": "medium", "created_at": "2024-01-01T11:00:00"}
]

# Analytics data storage
analytics = {
    "api_calls": 0,
    "endpoints_hit": {},
    "errors": []
}

# Middleware to track analytics
@app.before_request
def track_request():
    analytics["api_calls"] += 1
    endpoint = request.endpoint or "unknown"
    analytics["endpoints_hit"][endpoint] = analytics["endpoints_hit"].get(endpoint, 0) + 1

# Home route
@app.route('/')
def home():
    return jsonify({
        "message": "Welcome to the Enhanced API!",
        "status": "online",
        "version": "2.0",
        "features": [
            "User management",
            "Task management with priorities",
            "Analytics tracking",
            "Data export capabilities",
            "Health monitoring"
        ],
        "endpoints": {
            "GET /": "This help message",
            "GET /api/users": "Get all users",
            "GET /api/users/<id>": "Get a specific user",
            "POST /api/users": "Create a new user",
            "PUT /api/users/<id>": "Update a user",
            "DELETE /api/users/<id>": "Delete a user",
            "GET /api/tasks": "Get all tasks (supports ?completed=true/false filter)",
            "POST /api/tasks": "Create a new task",
            "PUT /api/tasks/<id>": "Update a task",
            "DELETE /api/tasks/<id>": "Delete a task",
            "GET /api/analytics": "Get API usage analytics",
            "GET /api/export/users": "Export users as JSON",
            "GET /api/export/tasks": "Export tasks as JSON",
            "GET /api/stats": "Get statistics summary",
            "GET /api/time": "Get current server time",
            "GET /health": "Health check endpoint"
        }
    })

# Health check endpoint (required by many hosting platforms)
@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "uptime": "running",
        "database": "in-memory",
        "total_users": len(users),
        "total_tasks": len(tasks)
    }), 200

# Get current time
@app.route('/api/time')
def get_time():
    return jsonify({
        "current_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "timestamp": datetime.now().timestamp(),
        "timezone": "UTC"
    })

# ==================== USER ENDPOINTS ====================

# Get all users
@app.route('/api/users', methods=['GET'])
def get_users():
    # Support pagination
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    start = (page - 1) * per_page
    end = start + per_page
    
    return jsonify({
        "success": True,
        "count": len(users),
        "page": page,
        "per_page": per_page,
        "users": users[start:end]
    })

# Get a specific user
@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = next((u for u in users if u["id"] == user_id), None)
    if user:
        return jsonify({
            "success": True,
            "user": user
        })
    return jsonify({
        "success": False,
        "error": "User not found"
    }), 404

# Create a new user
@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    
    if not data or 'name' not in data or 'email' not in data:
        return jsonify({
            "success": False,
            "error": "Name and email are required"
        }), 400
    
    # Check if email already exists
    if any(u['email'] == data['email'] for u in users):
        return jsonify({
            "success": False,
            "error": "Email already exists"
        }), 400
    
    new_user = {
        "id": max([u['id'] for u in users], default=0) + 1,
        "name": data['name'],
        "email": data['email'],
        "created_at": datetime.now().isoformat()
    }
    users.append(new_user)
    
    return jsonify({
        "success": True,
        "message": "User created successfully",
        "user": new_user
    }), 201

# Update a user
@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = next((u for u in users if u["id"] == user_id), None)
    
    if not user:
        return jsonify({
            "success": False,
            "error": "User not found"
        }), 404
    
    data = request.get_json()
    
    if 'name' in data:
        user['name'] = data['name']
    if 'email' in data:
        # Check if new email already exists (excluding current user)
        if any(u['email'] == data['email'] and u['id'] != user_id for u in users):
            return jsonify({
                "success": False,
                "error": "Email already exists"
            }), 400
        user['email'] = data['email']
    
    user['updated_at'] = datetime.now().isoformat()
    
    return jsonify({
        "success": True,
        "message": "User updated successfully",
        "user": user
    })

# Delete a user
@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    global users
    user = next((u for u in users if u["id"] == user_id), None)
    
    if not user:
        return jsonify({
            "success": False,
            "error": "User not found"
        }), 404
    
    users = [u for u in users if u["id"] != user_id]
    
    return jsonify({
        "success": True,
        "message": "User deleted successfully"
    })

# ==================== TASK ENDPOINTS ====================

# Get all tasks
@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    # Support filtering by completion status and priority
    completed = request.args.get('completed')
    priority = request.args.get('priority')
    
    filtered_tasks = tasks
    
    if completed is not None:
        completed_bool = completed.lower() == 'true'
        filtered_tasks = [t for t in filtered_tasks if t['completed'] == completed_bool]
    
    if priority:
        filtered_tasks = [t for t in filtered_tasks if t.get('priority') == priority.lower()]
    
    return jsonify({
        "success": True,
        "count": len(filtered_tasks),
        "total_tasks": len(tasks),
        "tasks": filtered_tasks
    })

# Create a new task
@app.route('/api/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    
    if not data or 'title' not in data:
        return jsonify({
            "success": False,
            "error": "Title is required"
        }), 400
    
    new_task = {
        "id": max([t['id'] for t in tasks], default=0) + 1,
        "title": data['title'],
        "completed": data.get('completed', False),
        "priority": data.get('priority', 'medium'),
        "created_at": datetime.now().isoformat()
    }
    tasks.append(new_task)
    
    return jsonify({
        "success": True,
        "message": "Task created successfully",
        "task": new_task
    }), 201

# Update a task
@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    task = next((t for t in tasks if t["id"] == task_id), None)
    
    if not task:
        return jsonify({
            "success": False,
            "error": "Task not found"
        }), 404
    
    data = request.get_json()
    
    if 'title' in data:
        task['title'] = data['title']
    if 'completed' in data:
        task['completed'] = data['completed']
    if 'priority' in data:
        task['priority'] = data['priority']
    
    task['updated_at'] = datetime.now().isoformat()
    
    return jsonify({
        "success": True,
        "message": "Task updated successfully",
        "task": task
    })

# Delete a task
@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    global tasks
    task = next((t for t in tasks if t["id"] == task_id), None)
    
    if not task:
        return jsonify({
            "success": False,
            "error": "Task not found"
        }), 404
    
    tasks = [t for t in tasks if t["id"] != task_id]
    
    return jsonify({
        "success": True,
        "message": "Task deleted successfully"
    })

# ==================== ANALYTICS & STATS ENDPOINTS ====================

# Get API analytics
@app.route('/api/analytics')
def get_analytics():
    return jsonify({
        "success": True,
        "analytics": {
            "total_api_calls": analytics["api_calls"],
            "endpoints_usage": analytics["endpoints_hit"],
            "error_count": len(analytics["errors"]),
            "recent_errors": analytics["errors"][-10:]  # Last 10 errors
        }
    })

# Get statistics
@app.route('/api/stats')
def get_stats():
    completed_tasks = sum(1 for t in tasks if t['completed'])
    incomplete_tasks = len(tasks) - completed_tasks
    
    priority_breakdown = {}
    for task in tasks:
        priority = task.get('priority', 'medium')
        priority_breakdown[priority] = priority_breakdown.get(priority, 0) + 1
    
    return jsonify({
        "success": True,
        "statistics": {
            "users": {
                "total": len(users),
                "recent": len([u for u in users if 'created_at' in u])
            },
            "tasks": {
                "total": len(tasks),
                "completed": completed_tasks,
                "incomplete": incomplete_tasks,
                "completion_rate": f"{(completed_tasks / len(tasks) * 100):.1f}%" if tasks else "0%",
                "by_priority": priority_breakdown
            },
            "api": {
                "total_calls": analytics["api_calls"],
                "unique_endpoints": len(analytics["endpoints_hit"])
            }
        }
    })

# Export users data
@app.route('/api/export/users')
def export_users():
    return jsonify({
        "success": True,
        "export_date": datetime.now().isoformat(),
        "count": len(users),
        "data": users
    })

# Export tasks data
@app.route('/api/export/tasks')
def export_tasks():
    return jsonify({
        "success": True,
        "export_date": datetime.now().isoformat(),
        "count": len(tasks),
        "data": tasks
    })

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    analytics["errors"].append({
        "type": "404",
        "message": "Endpoint not found",
        "timestamp": datetime.now().isoformat()
    })
    return jsonify({
        "success": False,
        "error": "Endpoint not found",
        "available_endpoints": "/api/help"
    }), 404

@app.errorhandler(500)
def internal_error(error):
    analytics["errors"].append({
        "type": "500",
        "message": str(error),
        "timestamp": datetime.now().isoformat()
    })
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500

@app.errorhandler(400)
def bad_request(error):
    analytics["errors"].append({
        "type": "400",
        "message": str(error),
        "timestamp": datetime.now().isoformat()
    })
    return jsonify({
        "success": False,
        "error": "Bad request"
    }), 400

if __name__ == '__main__':
    # Get port from environment variable (required for deployment)
    port = int(os.environ.get('PORT', 5000))
    
    # Run the app
    # debug=False in production for security
    app.run(
        debug=os.environ.get('FLASK_ENV') == 'development',
        host='0.0.0.0',
        port=port
    )

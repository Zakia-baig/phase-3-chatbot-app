import React from 'react';
import axios from 'axios';

const Sidebar = ({ tasks, fetchTasks, currentUser }) => {
  // Permanently visible sidebar - no toggle needed

  // Function to edit task
  const editTask = async (taskId, currentTitle) => {
    const newTitle = prompt("Edit your task:", currentTitle);
    if (newTitle !== null && newTitle.trim() !== '' && newTitle !== currentTitle) {
      try {
        await axios.put(`${process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'}/api/tasks/${taskId}`, {
          title: newTitle,
          user_id: currentUser.id
        });
        // Refresh tasks
        fetchTasks();
      } catch (error) {
        console.error('Error editing task:', error);
        alert('Failed to edit task. Please try again.');
      }
    }
  };

  // Function to delete task
  const deleteTask = async (taskId) => {
    if (window.confirm("Are you sure you want to delete this task?")) {
      try {
        await axios.delete(`${process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'}/api/tasks/${taskId}`, {
          params: { user_id: currentUser.id }
        });
        // Refresh tasks
        fetchTasks();
      } catch (error) {
        console.error('Error deleting task:', error);
        alert('Failed to delete task. Please try again.');
      }
    }
  };

  // Function to toggle task completion
  const toggleTaskComplete = async (taskId) => {
    try {
      await axios.put(`${process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'}/api/tasks/${taskId}/toggle`, {
        user_id: currentUser.id
      });
      // Refresh tasks
      fetchTasks();
    } catch (error) {
      console.error('Error toggling task:', error);
    }
  };

  return (
    <div style={{
      width: '280px',
      minWidth: '280px',
      background: 'rgba(255, 255, 255, 0.95)',
      backdropFilter: 'blur(20px)',
      borderRight: '1px solid rgba(229, 231, 235, 0.5)',
      display: 'flex',
      flexDirection: 'column',
      overflow: 'hidden',
      position: 'relative',
      zIndex: 10,
      height: '100vh'
    }}>
      <div style={{
        padding: '20px',
        borderBottom: '1px solid rgba(229, 231, 235, 0.5)',
        background: 'rgba(255, 255, 255, 0.3)'
      }}>
        <h3 style={{
          margin: 0,
          fontSize: '18px',
          fontWeight: '600',
          color: '#1f2937',
          textAlign: 'center'
        }}>
          📝 Add Task AI
        </h3>
      </div>
      <div style={{
        flex: 1,
        overflowY: 'auto',
        padding: '16px'
      }}>
        {tasks.length === 0 ? (
          <p style={{ color: '#9ca3af', textAlign: 'center', marginTop: '20px' }}>No tasks yet</p>
        ) : (
          tasks.map((task) => (
            <div
              key={task.id}
              style={{
                background: 'rgba(255, 255, 255, 0.9)',
                backdropFilter: 'blur(10px)',
                borderRadius: '12px',
                padding: '12px',
                marginBottom: '12px',
                border: '1px solid rgba(229, 231, 235, 0.5)',
                boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.05)'
              }}
            >
              <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-start',
                marginBottom: '8px',
                gap: '8px'
              }}>
                <span style={{
                  flex: 1,
                  textDecoration: task.completed ? 'line-through' : 'none',
                  color: task.completed ? '#9ca3af' : '#1f2937',
                  fontWeight: task.completed ? '400' : '500',
                  wordWrap: 'break-word',
                  wordBreak: 'break-word',
                  whiteSpace: 'normal',
                  lineHeight: '1.4'
                }}>
                  {task.title}
                </span>
                <div style={{
                  display: 'flex',
                  gap: '6px',
                  flexShrink: 0
                }}>
                  <button
                    onClick={() => editTask(task.id, task.title)}
                    style={{
                      background: '#3b82f6',
                      border: 'none',
                      borderRadius: '6px',
                      padding: '4px 8px',
                      cursor: 'pointer',
                      fontSize: '11px',
                      color: 'white',
                      whiteSpace: 'nowrap'
                    }}
                  >
                    Edit
                  </button>
                  <button
                    onClick={() => deleteTask(task.id)}
                    style={{
                      background: '#ef4444',
                      border: 'none',
                      borderRadius: '6px',
                      padding: '4px 8px',
                      cursor: 'pointer',
                      fontSize: '11px',
                      color: 'white',
                      whiteSpace: 'nowrap'
                    }}
                  >
                    Delete
                  </button>
                </div>
              </div>
              <small style={{
                color: '#9ca3af',
                fontSize: '11px',
                textAlign: 'right',
                display: 'block'
              }}>
                {new Date(task.created_at || task.createdAt).toLocaleDateString()}
              </small>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default Sidebar;
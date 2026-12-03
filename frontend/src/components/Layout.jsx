import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { LayoutDashboard, FolderKanban, ListTodo, LogOut, Sparkles } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
export default function Layout() {
  const { user, logout } = useAuth(); const navigate = useNavigate();
  const leave = async () => { await logout(); navigate('/login'); };
  return <div className="app-shell"><aside className="sidebar"><div className="brand"><span className="brand-mark">A</span><span>arth<span className="brand-dot">.</span></span></div><div className="workspace-label">WORKSPACE</div><nav><NavLink to="/" end><LayoutDashboard size={18}/> Overview</NavLink><NavLink to="/projects"><FolderKanban size={18}/> Projects</NavLink></nav><div className="sidebar-bottom"><div className="help-card"><Sparkles size={17}/><strong>Make progress</strong><p>Small steps build great projects.</p></div><div className="profile"><div className="avatar">{user?.name?.[0]?.toUpperCase() || 'U'}</div><div className="profile-info"><strong>{user?.name}</strong><span>{user?.email}</span></div><button className="icon-button" onClick={leave} title="Log out"><LogOut size={17}/></button></div></div></aside><main className="main-area"><header className="topbar"><div><span className="eyebrow">YOUR WORKSPACE</span><h1>Project overview</h1></div><div className="topbar-user"><span className="online-dot"/> All systems ready</div></header><div className="page-content"><Outlet/></div></main></div>;
}

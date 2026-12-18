import { Activity, ArrowRight, ChevronDown, CircleHelp, LayoutDashboard, LogOut, Settings, Users, WalletCards } from 'lucide-react';
import Avatar from './Avatar.jsx';

export default function Sidebar({ page, setPage }) {
  return <aside className="sidebar">
    <div className="brand"><span className="brand-mark">a</span><span>acme<span className="brand-dot">.</span><small>PEOPLE</small></span></div>
    <div className="workspace-switch"><span className="workspace-icon">A</span><span><b>Acme Corporation</b><small>People workspace</small></span><ChevronDown size={15} /></div>
    <p className="nav-label">WORKSPACE</p>
    <button className={`nav-link ${page === 'overview' ? 'active' : ''}`} onClick={() => setPage('overview')}><LayoutDashboard size={17} /> Overview</button>
    <button className={`nav-link ${page === 'employees' ? 'active' : ''}`} onClick={() => setPage('employees')}><Users size={17} /> Employees <span className="nav-count">10k</span></button>
    <button className="nav-link muted" disabled title="Not included in this assessment"><WalletCards size={17} /> Payroll</button>
    <button className="nav-link muted" disabled title="Not included in this assessment"><Activity size={17} /> Reports</button>
    <div className="sidebar-bottom"><div className="sidebar-help"><span className="help-icon"><CircleHelp size={17} /></span><b>Need a hand?</b><small>Visit the help center</small><ArrowRight size={14} /></div><button className="nav-link"><Settings size={17} /> Settings</button><button className="profile"><Avatar name="Alex Morgan" /><span><b>Alex Morgan</b><small>HR Manager</small></span><LogOut size={16} /></button></div>
  </aside>;
}

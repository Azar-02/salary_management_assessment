import { Bell, CircleHelp } from 'lucide-react';

export default function Topbar({ title, subtitle, action }) {
  return <header className="topbar"><div><p className="breadcrumb">People <span>/</span> {title}</p><h1>{title}</h1><p className="page-subtitle">{subtitle}</p></div><div className="top-actions"><button className="icon-button" aria-label="Notifications"><Bell size={18} /><i /></button><button className="help-button"><CircleHelp size={16} /> Help</button>{action}</div></header>;
}

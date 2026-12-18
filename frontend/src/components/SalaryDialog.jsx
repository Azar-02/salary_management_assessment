import { useEffect, useState } from 'react';
import { CalendarDays, Check, LoaderCircle, X } from 'lucide-react';
import { api, countries, currencies, departments, money, today } from '../lib/data.js';
import Avatar from './Avatar.jsx';

export default function SalaryDialog({ employeeId, onClose, onSaved }) {
  const [employee, setEmployee] = useState(null);
  const [loading, setLoading] = useState(Boolean(employeeId));
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [form, setForm] = useState({ full_name: '', email: '', country: 'United States', department: 'Engineering', annual_amount: '', currency: 'USD', effective_date: today });
  useEffect(() => { if (employeeId) api(`/api/employees/${employeeId}`).then(data => { setEmployee(data); setForm(current => ({ ...current, annual_amount: data.annual_amount || '', currency: data.currency || 'USD' })); }).catch(err => setError(err.message)).finally(() => setLoading(false)); }, [employeeId]);

  const submit = async event => {
    event.preventDefault(); setSaving(true); setError('');
    const body = { ...form, annual_amount: Number(form.annual_amount) };
    try {
      if (employeeId) await api(`/api/employees/${employeeId}/salary`, { method: 'POST', body: JSON.stringify(body) });
      else await api('/api/employees', { method: 'POST', body: JSON.stringify(body) });
      await onSaved(); onClose();
    } catch (err) { setError(err.message); }
    finally { setSaving(false); }
  };

  return <div className="modal-backdrop" onMouseDown={event => event.target === event.currentTarget && onClose()}><section className="salary-dialog" role="dialog" aria-modal="true" aria-labelledby="dialog-title"><div className="dialog-top"><div><span className="dialog-eyebrow">COMPENSATION RECORD</span><h2 id="dialog-title">{employeeId ? 'Manage salary' : 'Add employee'}</h2></div><button className="icon-button" onClick={onClose} aria-label="Close dialog"><X size={19} /></button></div>
    {loading ? <div className="dialog-loading"><LoaderCircle className="spin" /> Loading employee…</div> : (employeeId && !employee) ? <div className="dialog-loading">{error || 'Employee could not be loaded.'}</div> : <>
      {employee && <><div className="dialog-person"><Avatar name={employee.full_name} size="large" /><div><b>{employee.full_name}</b><span>{employee.employee_code} · {employee.department}</span><small>{employee.country}</small></div><span className={`status-pill ${employee.status === 'Active' ? 'active' : employee.status === 'On leave' ? 'leave' : 'inactive'}`}><i />{employee.status}</span></div><div className="current-salary"><span>Current annual base salary</span><b>{money(employee.annual_amount, employee.currency)}</b><small>Effective since {employee.effective_date}</small></div></>}
      <form onSubmit={submit}><div className="form-section-title"><span>{employee ? 'Update salary' : 'Employee details'}</span><small>{employee ? 'Salary history is retained automatically' : 'A unique employee ID will be assigned'}</small></div>
      {!employee && <><label className="form-label">Full name<div className="amount-input"><input required maxLength="120" autoComplete="name" value={form.full_name} onChange={event => setForm({ ...form, full_name: event.target.value })} placeholder="e.g. Avery Bennett" /></div></label><label className="form-label">Work email<div className="amount-input"><input required type="email" maxLength="254" autoComplete="email" value={form.email} onChange={event => setForm({ ...form, email: event.target.value })} placeholder="name@company.com" /></div></label><div className="form-row"><label className="form-label">Country<div className="amount-input"><select required value={form.country} onChange={event => setForm({ ...form, country: event.target.value })}>{countries.map(country => <option key={country}>{country}</option>)}</select></div></label><label className="form-label">Department<div className="amount-input"><select required value={form.department} onChange={event => setForm({ ...form, department: event.target.value })}>{departments.map(department => <option key={department}>{department}</option>)}</select></div></label></div></>}
      <label className="form-label">Annual amount<div className="amount-input"><input required min="0.01" max="100000000" step="0.01" type="number" value={form.annual_amount} onChange={event => setForm({ ...form, annual_amount: event.target.value })} /><select aria-label="Currency" value={form.currency} onChange={event => setForm({ ...form, currency: event.target.value })}>{currencies.map(code => <option key={code}>{code}</option>)}</select></div></label><label className="form-label">Effective date<div className="date-input"><CalendarDays size={16} /><input required type="date" value={form.effective_date} onChange={event => setForm({ ...form, effective_date: event.target.value })} /></div></label>
      {error && <p className="form-error">{error}</p>}<div className="dialog-actions"><button type="button" className="button secondary" onClick={onClose}>Cancel</button><button className="button primary" disabled={saving}>{saving ? <><LoaderCircle size={15} className="spin" /> Saving…</> : <><Check size={15} /> {employee ? 'Save salary change' : 'Create employee'}</>}</button></div></form>
      {employee && <div className="history-block"><div className="form-section-title"><span>Salary history</span><small>{employee.history?.length || 0} record{employee.history?.length === 1 ? '' : 's'}</small></div>{employee.history?.map(record => <div className="history-row" key={record.id}><span className="history-dot" /><div><b>{money(record.annual_amount, record.currency)}</b><small>Effective {record.effective_date}</small></div><span>{record.currency}</span></div>)}</div>}
    </>}
    </section></div>;
}

import { useCallback, useEffect, useMemo, useState } from 'react';
import { Check, X } from 'lucide-react';
import { api } from './lib/data.js';
import EmployeeDirectory from './components/EmployeeDirectory.jsx';
import Overview from './components/Overview.jsx';
import SalaryDialog from './components/SalaryDialog.jsx';
import Sidebar from './components/Sidebar.jsx';

const PAGE_SIZE = 25;

export default function App() {
  const [page, setPage] = useState('overview');
  const [summary, setSummary] = useState(null);
  const [summaryLoading, setSummaryLoading] = useState(true);
  const [rows, setRows] = useState([]);
  const [total, setTotal] = useState(0);
  const [tableLoading, setTableLoading] = useState(false);
  const [pageNumber, setPageNumber] = useState(1);
  const [filters, setFilters] = useState({ search: '', country: '', department: '', status: '' });
  const [dialogEmployee, setDialogEmployee] = useState(undefined);
  const [toast, setToast] = useState('');
  const filterString = useMemo(() => new URLSearchParams({ ...filters, page: pageNumber, page_size: PAGE_SIZE }).toString(), [filters, pageNumber]);

  const loadSummary = useCallback(async () => {
    setSummaryLoading(true);
    try { setSummary(await api('/api/summary')); }
    catch (error) { setToast(error.message); }
    finally { setSummaryLoading(false); }
  }, []);

  const loadEmployees = useCallback(async () => {
    setTableLoading(true);
    try { const data = await api(`/api/employees?${filterString}`); setRows(data.items); setTotal(data.total); }
    catch (error) { setToast(error.message); }
    finally { setTableLoading(false); }
  }, [filterString]);

  useEffect(() => { loadSummary(); }, [loadSummary]);
  useEffect(() => { loadEmployees(); }, [loadEmployees]);
  useEffect(() => {
    if (!toast) return undefined;
    const timer = setTimeout(() => setToast(''), 3500);
    return () => clearTimeout(timer);
  }, [toast]);

  const handleSaved = async () => {
    await Promise.all([loadSummary(), loadEmployees()]);
    setToast('Salary change saved and history updated.');
  };

  return <div className="app-shell">
    <Sidebar page={page} setPage={setPage} />
    <main className="main-content">
      {page === 'overview'
        ? <Overview summary={summary} loading={summaryLoading} onBrowse={() => setPage('employees')} />
        : <EmployeeDirectory rows={rows} total={total} page={pageNumber} setPage={setPageNumber} pageSize={PAGE_SIZE} filters={filters} setFilters={setFilters} loading={tableLoading} onEdit={setDialogEmployee} />}
    </main>
    {dialogEmployee !== undefined && <SalaryDialog employeeId={dialogEmployee} onClose={() => setDialogEmployee(undefined)} onSaved={handleSaved} />}
    {toast && <div className="toast"><Check size={16} />{toast}<button onClick={() => setToast('')} aria-label="Dismiss"><X size={15} /></button></div>}
  </div>;
}

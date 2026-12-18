export default function Avatar({ name, size = 'normal' }) {
  const initials = name?.split(' ').map(part => part[0]).slice(0, 2).join('').toUpperCase() || 'AC';
  const colors = ['lavender', 'mint', 'peach', 'sky', 'rose'];
  return <span className={`avatar ${size} ${colors[(name?.length || 0) % colors.length]}`}>{initials}</span>;
}

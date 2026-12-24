import Input from '../common/Input';

/** Champ de recherche de documents. */
export default function DocumentSearch({ value, onChange, placeholder = 'Rechercher un titre ou un contenu...' }) {
  return (
    <div className="doc-search">
      <Input
        type="search"
        label="Recherche"
        placeholder={placeholder}
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
    </div>
  );
}

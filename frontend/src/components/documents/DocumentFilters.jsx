import Select from '../common/Select';

/** Filtres combinables des documents (favoris, archivage). */
export default function DocumentFilters({ filters, onChange }) {
  const set = (key) => (e) => onChange({ ...filters, [key]: e.target.value });

  return (
    <div className="doc-filters" role="group" aria-label="Filtres des documents">
      <Select label="Favoris" value={filters.favorite ?? ''} onChange={set('favorite')}>
        <option value="">Tous</option>
        <option value="true">Favoris uniquement</option>
        <option value="false">Non favoris</option>
      </Select>
      <Select label="Archivage" value={filters.archived ?? ''} onChange={set('archived')}>
        <option value="">Tous</option>
        <option value="false">Non archivés</option>
        <option value="true">Archivés</option>
      </Select>
    </div>
  );
}

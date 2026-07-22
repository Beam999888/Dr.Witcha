import React, { useState, useMemo } from 'react';
import ActivityCard from './ActivityCard';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown, Filter, Search, Calendar, RefreshCw, RotateCcw } from 'lucide-react';
import { usePortfolioStore } from '../store/usePortfolioStore';

const Timeline: React.FC = () => {
  const { activitiesList, resetToDefault } = usePortfolioStore();
  const [selectedYear, setSelectedYear] = useState<number | 'all'>('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);

  // Group years and count activities
  const yearStats = useMemo(() => {
    const counts: Record<number, number> = {};
    activitiesList.forEach(a => {
      if (a.year) {
        counts[a.year] = (counts[a.year] || 0) + 1;
      }
    });
    const sortedYears = Object.keys(counts).map(Number).sort((a, b) => b - a);
    return { counts, sortedYears };
  }, [activitiesList]);

  const filteredActivities = useMemo(() => {
    return activitiesList.filter(a => {
      const matchYear = selectedYear === 'all' || a.year === selectedYear;
      const q = searchQuery.trim().toLowerCase();
      const matchQuery = !q || 
        a.title.toLowerCase().includes(q) || 
        a.context.toLowerCase().includes(q) || 
        a.where.toLowerCase().includes(q) ||
        a.date.toLowerCase().includes(q);
      return matchYear && matchQuery;
    });
  }, [activitiesList, selectedYear, searchQuery]);

  return (
    <div className="space-y-10">
      {/* Search & Filter Bar */}
      <div className="flex flex-col sm:flex-row items-center justify-between gap-4 bg-slate-50 p-4 rounded-3xl border border-slate-200/80 shadow-sm">
        
        {/* Search Input */}
        <div className="relative w-full sm:w-80">
          <Search size={18} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="ค้นหากิจกรรม, สถานที่, หัวข้อ..."
            className="w-full pl-11 pr-4 py-3 bg-white border border-slate-200 rounded-2xl text-sm text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-navy-600 focus:border-transparent transition-all shadow-sm"
          />
          {searchQuery && (
            <button 
              onClick={() => setSearchQuery('')} 
              className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-slate-400 hover:text-slate-600 bg-slate-100 rounded-full px-2 py-0.5"
            >
              ล้าง
            </button>
          )}
        </div>

        {/* Year Filter Dropdown */}
        <div className="relative w-full sm:w-64">
          <button
            onClick={() => setIsDropdownOpen(!isDropdownOpen)}
            className="w-full flex items-center justify-between px-5 py-3 bg-white border border-slate-200 rounded-2xl shadow-sm hover:border-navy-500 transition-all group"
          >
            <div className="flex items-center gap-2.5">
              <div className="p-1.5 bg-navy-50 text-navy-600 rounded-lg group-hover:bg-navy-600 group-hover:text-white transition-colors">
                <Filter size={16} />
              </div>
              <span className="font-bold text-slate-700 text-sm">
                {selectedYear === 'all' ? `ทุกปี พ.ศ. (${activitiesList.length})` : `ปี พ.ศ. ${selectedYear} (${yearStats.counts[selectedYear] || 0})`}
              </span>
            </div>
            <ChevronDown 
              size={18} 
              className={`text-slate-400 transition-transform duration-300 ${isDropdownOpen ? 'rotate-180' : ''}`} 
            />
          </button>

          <AnimatePresence>
            {isDropdownOpen && (
              <motion.div
                initial={{ opacity: 0, y: 8, scale: 0.96 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: 8, scale: 0.96 }}
                className="absolute top-full left-0 right-0 mt-2 bg-white border border-slate-100 rounded-2xl shadow-xl z-50 overflow-hidden"
              >
                <div className="max-h-72 overflow-y-auto py-2 custom-scrollbar">
                  <button
                    onClick={() => {
                      setSelectedYear('all');
                      setIsDropdownOpen(false);
                    }}
                    className={`w-full text-left px-5 py-2.5 flex items-center justify-between hover:bg-slate-50 transition-colors text-sm ${
                      selectedYear === 'all' ? 'text-navy-600 font-bold bg-navy-50/50' : 'text-slate-600'
                    }`}
                  >
                    <span>ทุกปี พ.ศ.</span>
                    <span className="text-xs px-2 py-0.5 bg-slate-100 rounded-full text-slate-500 font-medium">
                      {activitiesList.length} รายการ
                    </span>
                  </button>
                  {yearStats.sortedYears.map(year => (
                    <button
                      key={year}
                      onClick={() => {
                        setSelectedYear(year);
                        setIsDropdownOpen(false);
                      }}
                      className={`w-full text-left px-5 py-2.5 flex items-center justify-between hover:bg-slate-50 transition-colors text-sm ${
                        selectedYear === year ? 'text-navy-600 font-bold bg-navy-50/50' : 'text-slate-600'
                      }`}
                    >
                      <span>ปี พ.ศ. {year}</span>
                      <span className="text-xs px-2 py-0.5 bg-slate-100 rounded-full text-slate-500 font-medium">
                        {yearStats.counts[year]} รายการ
                      </span>
                    </button>
                  ))}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

      </div>

      {/* Filter Status Badge */}
      <div className="flex items-center justify-between px-2">
        <p className="text-sm text-slate-500 font-medium">
          แสดง <span className="font-bold text-slate-800">{filteredActivities.length}</span> รายการกิจกรรม
          {selectedYear !== 'all' && <span> ประจำปี พ.ศ. <strong className="text-navy-600">{selectedYear}</strong></span>}
          {searchQuery && <span> คำค้นหา "<strong className="text-navy-600">{searchQuery}</strong>"</span>}
        </p>
        
        {(selectedYear !== 'all' || searchQuery) && (
          <button
            onClick={() => {
              setSelectedYear('all');
              setSearchQuery('');
            }}
            className="flex items-center gap-1.5 text-xs text-navy-600 hover:text-navy-800 font-semibold bg-navy-50 px-3 py-1.5 rounded-full hover:bg-navy-100 transition-colors"
          >
            <RefreshCw size={12} />
            ล้างตัวกรองทั้งหมด
          </button>
        )}
      </div>

      {/* Timeline Content */}
      {filteredActivities.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-3xl border border-slate-100 shadow-sm">
          <div className="w-16 h-16 bg-slate-100 text-slate-400 rounded-full flex items-center justify-center mx-auto mb-4">
            <Calendar size={32} />
          </div>
          <h3 className="text-lg font-bold text-slate-700 mb-1">ไม่พบข้อมูลกิจกรรม</h3>
          <p className="text-slate-400 text-sm mb-4">ลองเปลี่ยนคำค้นหาหรือเลือกดูปี พ.ศ. อื่น</p>
          <button
            onClick={() => {
              setSelectedYear('all');
              setSearchQuery('');
            }}
            className="px-5 py-2 bg-navy-600 text-white font-medium text-sm rounded-xl hover:bg-navy-700 transition-colors shadow-sm"
          >
            แสดงกิจกรรมทั้งหมด
          </button>
        </div>
      ) : (
        <div className="py-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-2 gap-4">
            <AnimatePresence mode="popLayout">
              {filteredActivities.map((activity, index) => (
                <motion.div 
                  key={activity.id}
                  layout
                  initial={{ opacity: 0, scale: 0.95, y: 10 }}
                  animate={{ opacity: 1, scale: 1, y: 0 }}
                  exit={{ opacity: 0, scale: 0.95, y: 10 }}
                  transition={{ duration: 0.25, delay: Math.min(index * 0.02, 0.3) }}
                >
                  <ActivityCard activity={activity} index={index} />
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        </div>
      )}
    </div>
  );
};

export default Timeline;


<script setup>
import { ref, computed, onMounted } from 'vue';
import Swal from 'sweetalert2';
import { fetchRooms } from '../../services/roomService'

const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000"
const rooms = ref([]);
const isLoading = ref(false);

// Filtros
const searchQuery = ref("");
const typeFilter = ref("");

// Modal de detalles
const isDetailOpen = ref(false);
const selectedRoom = ref(null);
const activeImageIndex = ref(0);

// Convierte la ruta de la imagen en una URL completa que el navegador pueda cargar
const getImageUrl = (path) => {
    if(!path) return "";
    // Imágenes externas, locales (assets/public) o en base64 se usan tal cual
    if(
        path.startsWith("http") ||
        path.startsWith("/src/") ||
        path.startsWith("/assets/") ||
        path.startsWith("data:")
    ) return path;
    return `${backendUrl}${path}`;
};

// Da formato de moneda colombiana (COP) a un valor numérico
const formatCurrency = (value) => {
    return new Intl.NumberFormat("es-CO", {
        style: "currency",
        currency: "COP",
        maximumFractionDigits: 0,
    }).format(Number(value || 0));
};

// Revisa si una habitación tiene un descuento válido (mayor a 0)
const hasDiscount = (room) => {
    return Number(room.discount_percentage || 0) > 0;
};

// Calcula el precio final por noche aplicando el porcentaje de descuento
const getFinalPrice = (room) => {
    const price = Number(room.price_per_night || 0);
    const discount = Number(room.discount_percentage || 0);
    return price - (price * discount) / 100;
};

// Lista de tipos únicos de habitación para llenar el filtro
const roomTypes = computed(() => {
    return [...new Set(rooms.value.map((room) => room.type))];
});

// Muestra todas las habitaciones que coincidan con la búsqueda y el tipo
const filteredRooms = computed(() => {
    const query = searchQuery.value.toLowerCase().trim();
    return rooms.value.filter((room) => {
        const matchesType = !typeFilter.value || room.type === typeFilter.value;
        const matchesQuery =
            !query ||
            room.room_number.toLowerCase().includes(query) ||
            room.type.toLowerCase().includes(query) ||
            (room.description && room.description.toLowerCase().includes(query));
        return matchesType && matchesQuery;
    });
});

// Imagen principal que se ve en el modal de detalles
const activeImage = computed(() => {
    const images = selectedRoom.value?.images;
    if(!Array.isArray(images) || images.length === 0) return "";
    return getImageUrl(images[activeImageIndex.value]);
});

// Trae las habitaciones desde el backend y las guarda en la lista
const loadRooms = async () => {
    isLoading.value = true;
    try {
        rooms.value = await fetchRooms();
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error al cargar",
            text: error.response?.data?.detail || "No se pudieron obtener las habitaciones",
            confirmButtonColor: "#0284c7"
        });
    } finally {
        isLoading.value = false;
    }
};

// Abre el modal con los detalles de la habitación a la que se le hizo click
const openDetail = (room) => {
    selectedRoom.value = room;
    activeImageIndex.value = 0;
    isDetailOpen.value = true;
};

// Cierra el modal de detalles y limpia la habitación seleccionada
const closeDetail = () => {
    isDetailOpen.value = false;
    selectedRoom.value = null;
};

// Cambia la imagen principal del modal al hacer click en una miniatura
const selectImage = (index) => {
    activeImageIndex.value = index;
};

// Carga las habitaciones apenas se monta el componente
onMounted(() => {
    loadRooms();
});
// Devuelve el texto, el color y el ícono de la etiqueta según el estado (null si está disponible)
const getStatusTag = (status) => {
    const tags = {
        mantenimiento: {
            label: "En mantenimiento",
            icon: "fa-screwdriver-wrench",
            classes: "bg-amber-100 border-amber-200 text-amber-700",
        },
        ocupada: {
            label: "Ocupada",
            icon: "fa-user-lock",
            classes: "bg-slate-800/90 border-slate-700 text-white",
        },
    };
    return tags[status] || null;
};

</script>

<template>
    <div class="p-4 sm:p-6">
        <!--Encabezado-->
        <div class="mb-6">
            <h2 class="text-2xl font-bold text-slate-800">Nuestras habitaciones</h2>
            <p class="text-sm text-slate-500 mt-1">
                Encuentra la habitación ideal para tu estadía
            </p>
        </div>

        <!--Barra de filtros-->
        <div class="mb-6 rounded-2xl bg-white border border-slate-100 p-4 shadow-sm flex flex-col sm:flex-row gap-3">
            <div class="relative flex-1">
                <i class="fa-solid fa-magnifying-glass absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 text-sm"></i>
                <input
                    v-model="searchQuery"
                    placeholder="Buscar por numero, tipo o descripción..."
                    class="w-full rounded-lg border border-slate-300 pl-10 pr-5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                />
            </div>
            <select
                v-model="typeFilter"
                class="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm text-slate-700 capitalize focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 sm:w-52"
            >
                <option value="">Todos los tipos</option>
                <option v-for="t in roomTypes" :key="t" :value="t">{{ t }}</option>
            </select>
        </div>

        <!--Loader-->
        <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 text-slate-500">
            <i class="fa-solid fa-circle-notch fa-spin text-3xl text-sky-600 mb-3"></i>
            <p class="text-sm font-medium">Cargando habitaciones...</p>
        </div>

        <!--Estado vacio-->
        <div
            v-else-if="filteredRooms.length === 0"
            class="rounded-2xl bg-white border border-slate-100 p-12 text-center shadow-sm"
        >
            <div class="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-slate-100 text-slate-400 text-2xl">
                <i class="fa-solid fa-door-closed"></i>
            </div>
            <h3 class="font-semibold text-slate-800">No hay habitaciones para mostrar</h3>
            <p class="text-sm text-slate-500">Ajusta los filtros de búsqueda o vuelve más tarde</p>
        </div>

        <!--Tarjetas de habitaciones-->
        <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            <div
                v-for="room in filteredRooms"
                :key="room.id"
                @click="openDetail(room)"
                class="group cursor-pointer overflow-hidden rounded-2xl bg-white border border-slate-100 shadow-sm hover:shadow-md transition-shadow"
            >
                <!--Foto + etiquetas de descuento y estado-->
                <div class="relative aspect-video bg-slate-100 flex items-center justify-center overflow-hidden">
                    <img
                        v-if="room.images && room.images.length > 0"
                        :src="getImageUrl(room.images[0])"
                        alt="Foto habitacion"
                        class="h-full w-full object-cover group-hover:scale-105 transition-transform duration-300"
                    />
                    <i v-else class="fa-solid fa-bed text-3xl text-slate-400"></i>

                    <!--Etiqueta de descuento (arriba a la izquierda, solo si tiene)-->
                    <span
                        v-if="hasDiscount(room)"
                        class="absolute top-3 left-3 rounded-full bg-rose-600 px-2.5 py-1 text-xs font-bold text-white shadow"
                    >
                        -{{ Number(room.discount_percentage) }}%
                    </span>

                    <!--Etiqueta de estado (arriba a la derecha, solo mantenimiento u ocupada)-->
                    <span
                        v-if="getStatusTag(room.status)"
                        class="absolute top-3 right-3 inline-flex items-center gap-1 rounded-full border px-2.5 py-1 text-xs font-semibold shadow"
                        :class="getStatusTag(room.status).classes"
                    >
                        <i class="fa-solid text-[10px]" :class="getStatusTag(room.status).icon"></i>
                        {{ getStatusTag(room.status).label }}
                    </span>
                </div>

                <!--Informacion basica-->
                <div class="p-4">
                    <div class="flex items-center justify-between">
                        <span class="font-bold text-slate-800"># {{ room.room_number }}</span>
                        <span class="text-xs font-medium capitalize text-slate-500">{{ room.type }}</span>
                    </div>
                    <p class="mt-1 text-sm text-slate-500 line-clamp-2">
                        {{ room.description || "Sin descripcion" }}
                    </p>
                    <div class="mt-3 flex items-end gap-2">
                        <span class="text-lg font-bold text-sky-700">{{ formatCurrency(getFinalPrice(room)) }}</span>
                        <span v-if="hasDiscount(room)" class="text-xs text-slate-400 line-through mb-0.5">
                            {{ formatCurrency(room.price_per_night) }}
                        </span>
                        <span class="text-xs text-slate-500 mb-0.5">/ noche</span>
                    </div>
                </div>
            </div>
        </div>

        <!--Modal de detalles de la habitacion-->
        <div
            v-if="isDetailOpen && selectedRoom"
            @click.self="closeDetail"
            class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 overflow-y-auto"
        >
            <div class="w-full max-w-2xl rounded-2xl bg-white shadow-2xl border border-slate-100 overflow-hidden my-8">
                <!--Header del modal-->
                <div class="flex items-center justify-between border-b border-slate-100 px-6 py-4 bg-slate-50">
                    <h3 class="text-lg font-bold text-slate-800">
                        Habitación #{{ selectedRoom.room_number }}
                    </h3>
                    <button
                        type="button"
                        @click="closeDetail"
                        class="rounded-lg p-1.5 text-slate-400 hover:bg-slate-200 hover:text-slate-700 transition-colors"
                    >
                        <i class="fa-solid fa-xmark text-lg"></i>
                    </button>
                </div>

                <div class="p-6 space-y-4 max-h-[80vh] overflow-y-auto">
                    <!--Imagen principal-->
                    <div class="aspect-video rounded-xl bg-slate-100 overflow-hidden flex items-center justify-center">
                        <img v-if="activeImage" :src="activeImage" alt="Foto habitacion" class="h-full w-full object-cover" />
                        <i v-else class="fa-solid fa-bed text-4xl text-slate-400"></i>
                    </div>

                    <!--Miniaturas-->
                    <div v-if="selectedRoom.images && selectedRoom.images.length > 1" class="grid grid-cols-4 gap-2">
                        <button
                            v-for="(img, idx) in selectedRoom.images"
                            :key="idx"
                            type="button"
                            @click="selectImage(idx)"
                            class="aspect-video rounded-lg overflow-hidden border-2 transition-colors"
                            :class="idx === activeImageIndex ? 'border-sky-500' : 'border-transparent'"
                        >
                            <img :src="getImageUrl(img)" alt="Miniatura" class="h-full w-full object-cover" />
                        </button>
                    </div>

                    <!--Precio-->
                    <div class="flex items-end gap-3">
                        <span class="text-2xl font-bold text-sky-700">{{ formatCurrency(getFinalPrice(selectedRoom)) }}</span>
                        <template v-if="hasDiscount(selectedRoom)">
                            <span class="text-sm text-slate-400 line-through mb-1">{{ formatCurrency(selectedRoom.price_per_night) }}</span>
                            <span class="rounded-full bg-rose-100 border border-rose-200 px-2.5 py-0.5 text-xs font-bold text-rose-700 mb-1">
                                -{{ Number(selectedRoom.discount_percentage) }}%
                            </span>
                        </template>
                        <span class="text-sm text-slate-500 mb-1">/ noche</span>
                    </div>

                    <!--Tipo y capacidad-->
                    <div class="flex flex-wrap gap-4 text-sm text-slate-600">
                        <span class="capitalize">
                            <i class="fa-solid fa-bed text-xs text-slate-400"></i>
                            {{ selectedRoom.type }}
                        </span>
                        <span>
                            <i class="fa-solid fa-user-group text-xs text-slate-400"></i>
                            {{ selectedRoom.capacity }} {{ selectedRoom.capacity === 1 ? "persona" : "personas" }}
                        </span>
                    </div>
                    <!--Aviso de estado (mantenimiento u ocupada)-->
                    <p
                        v-if="getStatusTag(selectedRoom.status)"
                        class="rounded-lg border px-3 py-2 text-sm font-medium"
                        :class="getStatusTag(selectedRoom.status).classes"
                    >
                        <i class="fa-solid mr-1" :class="getStatusTag(selectedRoom.status).icon"></i>
                        {{ getStatusTag(selectedRoom.status).label }}: esta habitación no está disponible por ahora.
                    </p>
                    <!--Descripcion-->
                    <div>
                        <h4 class="text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">Descripción</h4>
                        <p class="text-sm text-slate-600">
                            {{ selectedRoom.description || "Sin descripcion" }}
                        </p>
                    </div>

                    <!--Amenidades-->
                    <div v-if="selectedRoom.amenities && selectedRoom.amenities.length > 0">
                        <h4 class="text-xs font-bold text-slate-700 uppercase tracking-wide mb-2">Amenidades</h4>
                        <div class="flex flex-wrap gap-2">
                            <span
                                v-for="(item, idx) in selectedRoom.amenities"
                                :key="idx"
                                class="inline-flex items-center rounded-full bg-sky-50 border border-sky-200 px-3 py-1 text-xs font-medium text-sky-700"
                            >
                                {{ item }}
                            </span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>
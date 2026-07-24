<!-- ListPageTemplate.vue — Main listing page template
     
     This is the most important template component in the application. It auto-generates
     list pages from model type definitions.
     
     How it works:
     1. A view passes type="brand" as a prop.
     2. This component looks up 'brand' in Objects (objects.js) to get the model.
     3. From the model, it gets: tableHeaders(), searchFields(), canSearch, canPaginate.
     4. It renders a search/filter panel, a data table, and pagination controls.
     5. When filters change, it calls model.search() or model.getList() to fetch data.
     
     Study the mounted() lifecycle hook carefully — it's where the auto-generation happens.
-->
<template>
  <v-container class="list-template-container" style="padding: 0">
    <v-layout wrap row>
      <v-container style="max-width: 100%">
        <v-card class="elevation-0">
          <!--Header-->
          <v-toolbar flat>
            <h3>
              {{ title }}
              <span style="margin-left: 15px" class="subheading">{{ subtitle }}</span>
              <transition name="fade">
                <v-progress-circular
                  v-if="pageLoading || loading"
                  color="secondary"
                  small
                  indeterminate
                  style="margin-left: 15px; position: absolute"
                ></v-progress-circular>
              </transition>
            </h3>
            <v-spacer></v-spacer>
            <slot name="header-center"></slot>
            <v-spacer></v-spacer>

            <!-- Filter toggle -->
            <v-tooltip bottom lazy>
              <template v-slot:activator="{ on }">
                <a-btn
                  :on="on"
                  icon="search"
                  :message="$t('filter')"
                  v-if="canSearch && !hideSearch"
                  :outline="filtersOpen"
                  color="secondary"
                  icononly
                  :onclick="toggleFilters"
                >
                  <v-icon>search</v-icon>
                </a-btn>
              </template>
              <span>{{ $t('filter') }}</span>
            </v-tooltip>

            <!-- Refresh button -->
            <a-btn
              v-if="canRefresh"
              icon="refresh"
              color="secondary"
              :message="$t('refresh')"
              icononly
              :onclick="refreshContents"
            ></a-btn>

            <!-- Slot for custom buttons (e.g., Create buttons) -->
            <slot name="header-actions"></slot>
          </v-toolbar>

          <!-- Second toolbar row (optional) -->
          <v-toolbar flat v-if="twoBars">
            <slot name="header-sub"></slot>
          </v-toolbar>

          <!--Filters section-->
          <v-expansion-panel v-model="filtersPanel" expand focusable>
            <v-expansion-panel-content>
              <div class="pl-3 pr-3">
                <filters v-if="filtersPanel[0]" v-model="search" :searchTypes="searchTypes" />
                <v-flex style="padding: 10px">
                  <v-btn depressed color="secondary" :disabled="!filtersEntered" @click="clearFilters()">
                    <v-icon left>clear</v-icon>{{ $t("clear") }}
                  </v-btn>
                </v-flex>
              </div>
            </v-expansion-panel-content>
          </v-expansion-panel>

          <v-divider></v-divider>

          <!-- Item list -->
          <div style="position: relative" v-if="type">
            <v-layout row wrap>
              <v-flex xs12>
                <template v-if="model && items">
                  <data-table
                    :path="model.name"
                    :items="items"
                    :headers="activeTableHeaders"
                    :loading="pageLoading"
                    @sort-changed="onSortChanged"
                  />
                </template>
              </v-flex>
            </v-layout>
          </div>
          <!-- Fallback when no type set -->
          <div style="position: relative" v-else>
            <v-layout row wrap v-if="!loading">
              <v-flex xs12>
                <v-list two-line>
                  <slot name="list-objects"></slot>
                </v-list>
              </v-flex>
            </v-layout>
          </div>

          <!-- Pagination -->
          <template v-if="canPaginate && !pageLoading">
            <v-flex row xs12>
              <tm-pagination
                v-if="canPaginate && maxPages > 1"
                v-model="page"
                :totalPages="maxPages"
              />
            </v-flex>
          </template>
        </v-card>
      </v-container>
    </v-layout>
  </v-container>
</template>

<script>
import Objects from '@/api/objects';
import Filters from '@/components/templates/Filters.vue';
import DataTable from '@/components/templates/DataTable';
import TmPagination from '@/components/core/Pagination.vue';

export default {
    data: () => ({
        filtersPanel: [false],
        filtersOpen: false,
        items: [],
        model: null,
        canSearch: false,
        canPaginate: false,
        search: {},
        searchTypes: [],
        maxPages: 1,
        page: 1,
        pageLoading: false,
        filtersEntered: false,
        initialized: false,
        headers: [],
        activeTableHeaders: [],
        sortBy: null,
        sortDesc: false,
        perPage: 12,
        debounceTimer: null,
        lastRequestId: 0,
    }),
    name: 'listpagetemplate',
    props: {
        title: {
            type: String,
            required: false,
        },
        subtitle: {
            type: String,
            required: false,
        },
        loading: {
            type: Boolean,
            required: false,
        },
        // Type is used to determine which model to use for the list.
        // The model must be registered in objects.js.
        type: {
            type: String,
            required: false,
        },
        canRefresh: {
            type: Boolean,
            required: false,
        },
        twoBars: {
            type: Boolean,
            required: false,
        },
        headerOverrides: {
            type: Array,
            required: false,
        },
        filterOverrides: {
            type: Object,
            required: false,
        },
        showFilterOverrides: {
            type: Boolean,
            required: false,
        },
        hideSearch: {
            type: Boolean,
            required: false,
        },
    },
    components: {
        Filters,
        DataTable,
        TmPagination,
    },
    methods: {
        toggleFilters: function () {
            this.filtersPanel = [!this.filtersOpen];
            this.filtersOpen = !this.filtersOpen;
        },
        getItems: function () {
            this.items = [];
            this.pageLoading = true;
            if (this.canSearch) {
                this.searchItems(this.page);
            } else if (this.canPaginate) {
                this.model.getList(this.page).then((response) => {
                    this.pageLoading = false;
                    this.items = response.entries;
                    this.maxPages = response.maxPages;
                });
            } else {
                this.model.getList().then((response) => {
                    this.pageLoading = false;
                    this.items = response;
                });
            }
        },
        clearFilters: function () {
            this.search = this.model.searchFields();
            let keys = Object.keys(this.search);
            for (let i = 0; i < keys.length; i++) {
                this.search[keys[i]] = null;
            }
        },
        searchItems: function (page) {
            this.lastRequestId += 1;
            const requestId = this.lastRequestId;

            this.items = [];
            this.pageLoading = true;

            if (!page) {
                this.page = 1;
            }

            let searchFilters = this.search;

            // Apply filter overrides if set
            if (this.$props.filterOverrides) {
                searchFilters = this.$props.filterOverrides;
            }

            this.model.search(searchFilters, this.page, this.sortBy, this.sortDesc, this.perPage).then((response) => {
                if (this.lastRequestId !== requestId) return;
                this.pageLoading = false;
                this.items = response.entries;
                this.maxPages = response.maxPages;
            });
        },
        refreshContents: function () {
            if (!this.filtersEntered) {
                this.getItems();
            } else {
                this.searchItems(this.page);
            }
        },
        onSortChanged: function (sortData) {
            this.sortBy = sortData.sortBy;
            this.sortDesc = sortData.descending;
            if (this.canSearch) {
                this.searchItems(this.page);
            } else {
                this.getItems();
            }
        },
    },
    watch: {
        page: function () {
            if (!this.initialized) return;
            if (!this.filtersEntered && !this.canSearch) {
                this.getItems();
            } else {
                this.searchItems(this.page);
            }
        },
        search: {
            handler(val) {
                if (this.debounceTimer) {
                    clearTimeout(this.debounceTimer);
                }
                this.debounceTimer = setTimeout(() => {
                    let keys = Object.keys(val);
                    this.filtersEntered = false;
                    for (let i = 0; i < keys.length; i++) {
                        if (val[keys[i]] != null) {
                            this.filtersEntered = true;
                            if (this.initialized) {
                                this.page = 1;
                            }
                        }
                    }
                    if (!this.filtersEntered) {
                        this.getItems();
                    } else {
                        this.searchItems(this.page);
                    }
                    this.initialized = true;
                }, 300);
            },
            deep: true,
        },
    },
    mounted() {
        // Auto-generate everything based on the type prop
        if (this.$props.type) {
            this.model = Objects[this.$props.type];

            if (!this.model) {
                console.warn('ListPageTemplate: type "' + this.$props.type + '" not found in objects.js!');
                return;
            }

            this.canSearch = this.model.canSearch;
            this.canPaginate = this.model.canPaginate;

            if (this.model.perPage) {
                this.perPage = this.model.perPage;
            }

            // Set table headers
            if (this.$props.headerOverrides) {
                this.activeTableHeaders = this.$props.headerOverrides;
            } else {
                this.activeTableHeaders = this.model.tableHeaders();
            }
            this.headers = [...this.activeTableHeaders];

            // Set up search filters
            if (this.canSearch) {
                if (this.$props.filterOverrides) {
                    this.search = this.$props.filterOverrides;
                    if (this.$props.showFilterOverrides) {
                        this.searchTypes = this.model.searchFields();
                    }
                    this.page = 1;
                } else {
                    this.search = this.model.searchFields();
                    this.searchTypes = this.model.searchFields();
                }
            } else {
                this.initialized = true;
                this.refreshContents();
            }

            // Listen for refresh events
            this.$bus.on('refresh' + this.$props.type + 'page', this.refreshContents);
        } else {
            console.warn('ListPageTemplate: type not set! Go to objects.js and register the model.');
        }
    },
    beforeDestroy() {
        if (this.$props.type) {
            this.$bus.off('refresh' + this.$props.type + 'page', this.refreshContents);
        }
    },
};
</script>

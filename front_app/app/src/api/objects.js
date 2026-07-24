// objects.js — Registry of all model types
//
// This file maps string keys to model objects so that components like
// ListPageTemplate can look up models by type name (e.g., type="brand").
//
// Usage:
//   import Objects from '@/api/objects'
//   Objects.brand.getList().then(response => { ... });

import Brand from '@/api/models/brand';
import Product from '@/api/models/product';
import Instance from '@/api/models/instance';
import InstanceGroup from '@/api/models/grouping/instancegroup';

// TODO: Import the remaining models once they are implemented:
// import Instance from '@/api/models/instance';
// import InstanceGroup from '@/api/models/grouping/instancegroup';
// import ScanGroup from '@/api/models/grouping/scangroup';
// import Scan from '@/api/models/scan';

const objects = {
    'brand': Brand,
    'product': Product,
    'instance': Instance,
    'instance_group': InstanceGroup,

    // TODO: Register the remaining models here:
    // 'instance': Instance,
    // 'instance_group': InstanceGroup,
    // 'scan_group': ScanGroup,
    // 'scan': Scan,
};

export default objects;

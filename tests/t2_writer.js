const col = db.getSiblingDB("riu_db").students;
const wc = (WC === "majority") ? { w: "majority", wtimeout: 2000 } : { w: 1 };
const sids = col.find({ campus: "M", cgpa: { $lt: 2.0 } }, { sid: 1, _id: 0 })
  .sort({ sid: 1 }).skip(0).limit(100).toArray().map(d => d.sid);

let tried = 0, acked = 0, errors = 0;

for (let i = 0; i < 100; i++) {
    tried++;
    try {
        let sid = sids[i % sids.length];
        col.updateOne(
            { campus: "M", sid: sid, cgpa: { $lt: 2.0 } },
            { $set: { status: "Probation", t2run: RUN } },
            { writeConcern: wc }
        );
        acked++;
    } catch (e) {
        errors++;
    }
    sleep(200);
}
print(JSON.stringify({ run: RUN, w: WC, tried: tried, acknowledged: acked, errors: errors }));
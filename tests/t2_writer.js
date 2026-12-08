const col = db.getSiblingDB("riu_db").students;
const wc = WC === "majority" ? { w: "majority", wtimeout: 1000 } : { w: 1 };
const sids = col.find({ campus: "M", cgpa: { $lt: 2.0 } }, { sid: 1, _id: 0 })
  .sort({ sid: 1 }).skip(SKIP).limit(20000).toArray().map(d => d.sid);

let tried = 0, acked = 0, errors = 0;
const end = Date.now() + DUR * 1000;
for (let i = 0; i < sids.length && Date.now() < end; i++) {
  tried++;
  try {
    col.updateOne({ campus: "M", sid: sids[i], cgpa: { $lt: 2.0 } },
                  { $set: { status: "Probation", t2run: RUN } }, { writeConcern: wc });
    acked++;
  } catch (e) {
    errors++;
  }
  sleep(5);
}
print(JSON.stringify({ run: RUN, w: WC, tried: tried, acknowledged: acked, errors: errors }));
